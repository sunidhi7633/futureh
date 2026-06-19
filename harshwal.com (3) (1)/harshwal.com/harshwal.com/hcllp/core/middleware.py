import logging

from decouple import config
from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.contrib.auth import authenticate, login as auth_login
from django.middleware.csrf import get_token

_mw_log = logging.getLogger(__name__)


class SimpleAuthMiddleware:
    ENABLED   = config('SITE_GATE_ENABLED', default=True, cast=bool)
    USERNAME  = config('SITE_GATE_USERNAME', default='harshwal')
    PASSWORD  = config('SITE_GATE_PASSWORD', default='')

    # Brute-force protection for the gate login (per client IP).
    GATE_MAX_ATTEMPTS    = config('SITE_GATE_MAX_ATTEMPTS', default=5, cast=int)
    GATE_LOCKOUT_SECONDS = config('SITE_GATE_LOCKOUT_SECONDS', default=900, cast=int)

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Gate disabled — pass all traffic straight through, still log visits
        if not self.ENABLED:
            response = self.get_response(request)
            self._log_visit(request)
            return response

        admin_prefix = getattr(settings, 'ADMIN_URL_PREFIX', 'admin-panel')

        # Skip auth for Django built-in admin (scrambled path)
        django_admin_prefix = getattr(settings, 'DJANGO_ADMIN_PREFIX', 'django-admin')
        if request.path.startswith(f'/{django_admin_prefix}/'):
            return self.get_response(request)

        # Skip auth for chatbot, scrambled admin panel, section-templates dashboard, and static/media assets
        if (
            request.path.startswith('/chatbot/')
            or request.path.startswith(f'/{admin_prefix}/')
            or request.path.startswith('/section-templates/')
            or request.path.startswith('/static/')
            or request.path.startswith('/media/')
        ):
            return self.get_response(request)

        # Handle login POST
        if request.method == 'POST' and request.POST.get('_login_form'):
            ip = self._get_client_ip(request)

            # Brute-force lockout: too many failures from this IP → refuse.
            if self._gate_is_locked(ip):
                request.session['login_error'] = (
                    'Too many failed attempts. Please try again later.'
                )
                return self.show_login(request)

            username = (request.POST.get('username') or '').strip()
            password = request.POST.get('password') or ''

            user = authenticate(request, username=username, password=password)
            if user is not None:
                auth_login(request, user)
                request.session['authenticated'] = True
                self._gate_reset(ip)
                return redirect('/')

            if username == self.USERNAME and password == self.PASSWORD:
                request.session['authenticated'] = True
                self._gate_reset(ip)
                return redirect('/')

            self._gate_record_failure(ip)
            request.session['login_error'] = 'Invalid username or password.'

        # Check if logged in
        if not request.session.get('authenticated'):
            return self.show_login(request)

        response = self.get_response(request)
        self._log_visit(request)
        return response

    def _log_visit(self, request):
        skip = ('/static/', '/media/', '/chatbot/', '/ckeditor/', '/favicon')
        if any(request.path.startswith(p) for p in skip):
            return
        try:
            from core.models import VisitorLog, VisitorSession
            from django.utils import timezone
            import user_agents

            ua_string   = request.META.get('HTTP_USER_AGENT', '')
            ua          = user_agents.parse(ua_string)
            ip          = self._get_client_ip(request)
            session_key = request.session.session_key or ''

            if ua.is_mobile:
                device_type = 'mobile'
            elif ua.is_tablet:
                device_type = 'tablet'
            else:
                device_type = 'pc'

            # Level 3 — Geographic location
            country, city, full_location = self._get_geo(ip)

            # Level 6 — Returning visitor (based on prior IP)
            is_returning = VisitorLog.objects.filter(ip_address=ip).exists()

            # ── Upsert VisitorSession ─────────────────────────────────────────
            visitor_session = None
            if session_key:
                visitor_session, created = VisitorSession.objects.get_or_create(
                    session_key=session_key,
                    defaults={
                        'ip_address':   ip,
                        'country':      country,
                        'city':         city,
                        'device_type':  device_type,
                        'browser':      f"{ua.browser.family} {ua.browser.version_string}".strip()[:100],
                        'os':           f"{ua.os.family} {ua.os.version_string}".strip()[:100],
                        'referrer':     request.META.get('HTTP_REFERER', '')[:500],
                        'is_returning': is_returning,
                    },
                )
                if not created:
                    # Update last_seen (auto) and increment page count
                    VisitorSession.objects.filter(pk=visitor_session.pk).update(
                        page_count=visitor_session.page_count + 1,
                    )
                    visitor_session.refresh_from_db()

            VisitorLog.objects.create(
                ip_address=ip,
                user_agent=ua_string[:500],
                os=f"{ua.os.family} {ua.os.version_string}".strip()[:100],
                browser=f"{ua.browser.family} {ua.browser.version_string}".strip()[:100],
                device_type=device_type,
                path=request.path[:500],
                referrer=request.META.get('HTTP_REFERER', '')[:500],
                session_key=session_key,
                session=visitor_session,
                method=request.method,
                country=country,
                city=city,
                full_location=full_location,
                is_returning=is_returning,
            )

            # Level 4 — Hot lead alert
            self._check_hot_lead(request, ip)

        except Exception as exc:
            _mw_log.error("_log_visit failed for %s: %s", request.path, exc, exc_info=True)

    def _get_client_ip(self, request):
        """
        Return the real client IP.

        X-Forwarded-For is client-controllable: a malicious visitor can prepend
        fake values on the LEFT. Only the entries appended by our own trusted
        reverse proxy (nginx) are reliable. With N trusted proxies in front, the
        real client is the Nth value counting from the RIGHT.
        """
        num_proxies = getattr(settings, 'TRUSTED_PROXY_COUNT', 1)
        xff = request.META.get('HTTP_X_FORWARDED_FOR', '')
        if xff and num_proxies > 0:
            parts = [p.strip() for p in xff.split(',') if p.strip()]
            if len(parts) >= num_proxies:
                return parts[-num_proxies]
        return request.META.get('REMOTE_ADDR')

    def _is_private_ip(self, ip):
        """Return True for loopback, link-local, and all RFC-1918 private ranges."""
        if not ip:
            return True
        if ip in ('127.0.0.1', '::1'):
            return True
        # IPv4 private ranges
        private_prefixes = (
            '10.',                          # 10.0.0.0/8
            '192.168.',                     # 192.168.0.0/16
            '169.254.',                     # 169.254.0.0/16 link-local
        )
        if any(ip.startswith(p) for p in private_prefixes):
            return True
        # 172.16.0.0/12 = 172.16.x.x – 172.31.x.x
        if ip.startswith('172.'):
            try:
                second_octet = int(ip.split('.')[1])
                if 16 <= second_octet <= 31:
                    return True
            except (IndexError, ValueError):
                pass
        return False

    def _get_geo(self, ip):
        import logging
        import os
        _log = logging.getLogger(__name__)
        try:
            import geoip2.database
            import geoip2.errors

            if self._is_private_ip(ip):
                return 'Local Network', 'Localhost', 'Local Network, Localhost'

            db_path = os.path.join(settings.BASE_DIR, 'geoip', 'GeoLite2-City.mmdb')
            if not os.path.exists(db_path):
                return '', '', ''

            with geoip2.database.Reader(db_path) as reader:
                try:
                    response = reader.city(ip)
                except geoip2.errors.AddressNotFoundError:
                    return '', '', ''

                country = response.country.name or ''
                city    = response.city.name or ''
                region  = response.subdivisions.most_specific.name or ''

                # GeoLite2 often omits city — fall back to region name
                display_city = city or region

                full_location = ', '.join(
                    p for p in (display_city, region if display_city != region else '', country)
                    if p
                )
                return country[:100], display_city[:100], full_location[:200]

        except Exception as exc:
            _log.debug("GeoIP lookup failed for %s: %s", ip, exc)
            return '', '', ''

    def _check_hot_lead(self, request, ip):
        try:
            from core.models import VisitorLog
            from django.utils import timezone
            from django.core.mail import send_mail
            from django.conf import settings as s
            import datetime

            if not request.path.startswith('/services/'):
                return

            since = timezone.now() - datetime.timedelta(hours=24)
            visit_count = VisitorLog.objects.filter(
                ip_address=ip,
                path__startswith='/services/',
                timestamp__gte=since,
            ).count()

            if visit_count == 3:
                service = request.path.replace('/services/', '').strip('/')
                send_mail(
                    subject=f'Hot Lead Alert — {service}',
                    message=(
                        f'IP {ip} has visited service pages {visit_count} times in the last 24 hours.\n\n'
                        f'Last page: {request.path}\n'
                        f'Time: {timezone.now():%Y-%m-%d %H:%M} UTC\n\n'
                        f'This visitor may be ready to contact. Follow up now.'
                    ),
                    from_email=s.DEFAULT_FROM_EMAIL,
                    recipient_list=[s.RFP_ADMIN_EMAIL],
                    fail_silently=True,
                )
        except Exception:
            pass

    # ── Site-gate brute-force protection (per client IP) ──────────────────
    def _gate_cache_key(self, ip):
        return f'site_gate_fail:{ip or "unknown"}'

    def _gate_is_locked(self, ip):
        return cache.get(self._gate_cache_key(ip), 0) >= self.GATE_MAX_ATTEMPTS

    def _gate_record_failure(self, ip):
        key = self._gate_cache_key(ip)
        if cache.get(key) is None:
            cache.set(key, 1, self.GATE_LOCKOUT_SECONDS)
        else:
            try:
                cache.incr(key)
            except ValueError:
                cache.set(key, 1, self.GATE_LOCKOUT_SECONDS)

    def _gate_reset(self, ip):
        cache.delete(self._gate_cache_key(ip))

    def show_login(self, request):
        get_token(request)
        error_message = ''
        error = request.session.pop('login_error', None)
        if error:
            error_message = str(error)
        return render(request, 'core/dev_login.html', {'error_message': error_message})
