from __future__ import annotations

import hashlib
import logging
import secrets
import time
from dataclasses import dataclass
from typing import Any

from django.apps import apps
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.cache import cache
from django.core.mail import EmailMultiAlternatives
from django.core import signing
from django.forms import modelform_factory
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.http import require_http_methods

from core.models import (
    FinancialAuditPage,
    GenericServicePage,
    HeroSlide,
    RFPSubmission,
    SampleBlogPost,
    SampleHeroSlide,
    SampleService,
    Service,
    ServicePage,
)

logger = logging.getLogger(__name__)


def _is_staff(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))


def staff_required(view_func):
    """Require the user to be staff AND to have completed 2FA this session."""
    from functools import wraps

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        namespace = _get_admin_namespace(request)
        login_name = f"{namespace}:login"
        if not _is_staff(request.user):
            return redirect(login_name)
        if not request.session.get("admin_2fa_verified"):
            # Valid Django session but 2FA not done (e.g. old session, or direct login bypass).
            logout(request)
            # Restore site-gate flag so the public pages remain accessible after forced re-auth.
            request.session["authenticated"] = True
            messages.warning(request, "Please sign in again to access the admin panel.")
            return redirect(login_name)
        return view_func(request, *args, **kwargs)

    return _wrapped


@dataclass(frozen=True)
class NavItem:
    title: str
    description: str
    url: str
    icon: str
    tags: list[str]
    type: str = "Section"


def _nav_index() -> list[NavItem]:
    return [
        NavItem(
            title="Dashboard",
            description="Admin overview and quick stats",
            url=reverse("admin_panel:dashboard"),
            icon="fa-tachometer-alt",
            tags=["dashboard", "home"],
            type="Page",
        ),
        # ── Website Settings ──────────────────────────────────────────────────
        NavItem(
            title="Site Settings",
            description="Edit footer year and global settings",
            url=reverse("admin_panel:model_edit", args=["SiteSetting"]),
            icon="fa-sliders-h",
            tags=["site", "settings", "footer"],
        ),
        NavItem(
            title="About Section (Homepage)",
            description="Edit homepage about content",
            url=reverse("admin_panel:model_edit", args=["AboutSection"]),
            icon="fa-info-circle",
            tags=["about", "homepage"],
        ),
        NavItem(
            title="Service Header (Homepage)",
            description="Edit homepage services section header",
            url=reverse("admin_panel:model_edit", args=["ServiceSection"]),
            icon="fa-layer-group",
            tags=["service", "header", "homepage"],
        ),
        NavItem(
            title="Why Choose Us (Homepage)",
            description="Edit homepage why-choose section",
            url=reverse("admin_panel:model_edit", args=["WhyChooseSection"]),
            icon="fa-question-circle",
            tags=["why", "choose", "homepage"],
        ),
        NavItem(
            title="About Us Page",
            description="Edit the full About Us page",
            url=reverse("admin_panel:model_edit", args=["AboutUsPage"]),
            icon="fa-user-tie",
            tags=["about", "page"],
        ),
        NavItem(
            title="Hero Slides",
            description="Manage homepage hero carousel slides",
            url=reverse("admin_panel:model_edit", args=["HeroSlide"]),
            icon="fa-images",
            tags=["hero", "slides", "carousel", "homepage"],
        ),
        # ── Services ──────────────────────────────────────────────────────────
        NavItem(
            title="All Services",
            description="List and manage dynamic service pages",
            url=reverse("admin_panel:service_list"),
            icon="fa-list",
            tags=["services", "dynamic"],
            type="Page",
        ),
        NavItem(
            title="Add Service",
            description="Create a new dynamic service page",
            url=reverse("admin_panel:service_add"),
            icon="fa-plus-circle",
            tags=["services", "add", "new"],
            type="Page",
        ),
        NavItem(
            title="Financial Audit Page",
            description="Edit full Financial Audit page content",
            url=reverse("admin_panel:model_edit", args=["FinancialAuditPage"]),
            icon="fa-clipboard-list",
            tags=["financial", "audit", "service"],
        ),
        NavItem(
            title="Service Pages (Legacy)",
            description="Manage additional legacy service templates",
            url=reverse("admin_panel:model_edit", args=["GenericServicePage"]),
            icon="fa-wand-magic-sparkles",
            tags=["service", "legacy", "templates"],
        ),
        # ── Industries ────────────────────────────────────────────────────────
        NavItem(
            title="All Industries",
            description="List and manage industries",
            url=reverse("admin_panel:industry_list"),
            icon="fa-industry",
            tags=["industries"],
            type="Page",
        ),
        NavItem(
            title="Add Industry",
            description="Create a new industry",
            url=reverse("admin_panel:industry_create"),
            icon="fa-plus-circle",
            tags=["industries", "add"],
            type="Page",
        ),
        # ── News / Blog ───────────────────────────────────────────────────────
        NavItem(
            title="All News Articles",
            description="List and manage news & insights articles",
            url=reverse("admin_panel:news_list"),
            icon="fa-newspaper",
            tags=["news", "blog", "articles"],
            type="Page",
        ),
        NavItem(
            title="Add News Article",
            description="Create a new news article",
            url=reverse("admin_panel:news_create"),
            icon="fa-plus-circle",
            tags=["news", "blog", "add"],
            type="Page",
        ),
        NavItem(
            title="News Hero Settings",
            description="Edit the /news/ page hero section",
            url=reverse("admin_panel:news_settings"),
            icon="fa-cog",
            tags=["news", "hero", "settings"],
        ),
        NavItem(
            title="Blog / Magazine Slider",
            description="Manage homepage blog slider cards",
            url=reverse("admin_panel:model_edit", args=["BlogPost"]),
            icon="fa-blog",
            tags=["blog", "slider", "homepage"],
        ),
        # ── Contact ───────────────────────────────────────────────────────────
        NavItem(
            title="Contact Submissions",
            description="View contact form submissions",
            url=reverse("admin_panel:contact_submissions"),
            icon="fa-inbox",
            tags=["contact", "submissions", "leads"],
            type="Page",
        ),
        NavItem(
            title="Chat Leads",
            description="View chatbot leads",
            url=reverse("admin_panel:chat_leads"),
            icon="fa-robot",
            tags=["chat", "leads", "chatbot"],
            type="Page",
        ),
        NavItem(
            title="Contact Page Settings",
            description="Edit contact page settings",
            url=reverse("admin_panel:contact_settings"),
            icon="fa-cog",
            tags=["contact", "settings"],
        ),
        NavItem(
            title="Office Locations",
            description="Manage office address listings",
            url=reverse("admin_panel:office_list"),
            icon="fa-map-marker-alt",
            tags=["contact", "offices", "locations"],
            type="Page",
        ),
        # ── RFP ───────────────────────────────────────────────────────────────
        NavItem(
            title="RFP Submissions",
            description="View all RFP submissions in a table",
            url=reverse("admin_panel:rfp_submissions"),
            icon="fa-envelope",
            tags=["rfp", "submissions", "leads"],
            type="Page",
        ),
        # ── Careers ───────────────────────────────────────────────────────────
        NavItem(
            title="Careers Hero Settings",
            description="Edit careers page hero section",
            url=reverse("admin_panel:career_hero"),
            icon="fa-star",
            tags=["careers", "hero"],
        ),
        NavItem(
            title="Career Jobs",
            description="Manage job listings",
            url=reverse("admin_panel:career_job_list"),
            icon="fa-suitcase",
            tags=["careers", "jobs"],
            type="Page",
        ),
        NavItem(
            title="Why Work Items",
            description="Manage why-work-here items on careers page",
            url=reverse("admin_panel:career_why_list"),
            icon="fa-heart",
            tags=["careers", "why"],
            type="Page",
        ),
        # ── Team ──────────────────────────────────────────────────────────────
        NavItem(
            title="Team Hero Settings",
            description="Edit our-team page hero section",
            url=reverse("admin_panel:team_hero"),
            icon="fa-star",
            tags=["team", "hero"],
        ),
        NavItem(
            title="Team Members",
            description="Manage team member profiles",
            url=reverse("admin_panel:team_member_list"),
            icon="fa-id-badge",
            tags=["team", "members"],
            type="Page",
        ),
        # ── GSA ───────────────────────────────────────────────────────────────
        NavItem(
            title="GSA Hero Settings",
            description="Edit GSA PSS contract page hero",
            url=reverse("admin_panel:gsa_hero"),
            icon="fa-file-contract",
            tags=["gsa", "contract", "hero"],
        ),
        NavItem(
            title="GSA Labor Categories",
            description="Manage GSA labor category details",
            url=reverse("admin_panel:gsa_labor_list"),
            icon="fa-layer-group",
            tags=["gsa", "labor", "categories"],
            type="Page",
        ),
        # ── Analytics ─────────────────────────────────────────────────────────
        NavItem(
            title="Analytics",
            description="Traffic overview, devices, referrers, click tracking",
            url=reverse("admin_panel:analytics"),
            icon="fa-chart-bar",
            tags=["analytics", "traffic", "visitors"],
            type="Page",
        ),
        NavItem(
            title="Visitor Sessions",
            description="Per-session visitor journeys",
            url=reverse("admin_panel:visitor_sessions"),
            icon="fa-route",
            tags=["analytics", "sessions", "visitors"],
            type="Page",
        ),
        NavItem(
            title="Visitor Logs",
            description="Raw page-visit log entries",
            url=reverse("admin_panel:visitor_logs"),
            icon="fa-chart-line",
            tags=["analytics", "logs", "visitors"],
            type="Page",
        ),
        NavItem(
            title="Click Logs",
            description="Button and link click tracking",
            url=reverse("admin_panel:click_logs"),
            icon="fa-mouse-pointer",
            tags=["analytics", "clicks"],
            type="Page",
        ),
        # ── Footer Pages ──────────────────────────────────────────────────────
        NavItem(
            title="Privacy Policy",
            description="Edit Privacy Policy page",
            url=reverse("admin_panel:footer_hero", args=["privacy"]),
            icon="fa-lock",
            tags=["footer", "privacy", "policy"],
        ),
        NavItem(
            title="Terms of Use",
            description="Edit Terms of Use page",
            url=reverse("admin_panel:footer_hero", args=["terms"]),
            icon="fa-gavel",
            tags=["footer", "terms"],
        ),
        NavItem(
            title="Membership & Certification",
            description="Edit Membership & Certification page",
            url=reverse("admin_panel:footer_hero", args=["membership"]),
            icon="fa-certificate",
            tags=["footer", "membership", "certification"],
        ),
    ]


_SAMPLE_MODELS = frozenset({
    "SampleHeroSlide",
    "SampleStat",
    "SampleAboutSection",
    "SampleServiceSection",
    "SampleService",
    "SampleWhyChooseSection",
    "SampleBlogSection",
    "SampleBlogPost",
    "SampleCTASection",
    "SampleSiteSetting",
})

_TRUST_COOKIE = "admin_trusted_device"
_TRUST_DAYS = 30  # overrideable via settings.ADMIN_TRUSTED_DEVICE_DAYS


def _make_trust_token(user) -> str:
    days = getattr(settings, "ADMIN_TRUSTED_DEVICE_DAYS", _TRUST_DAYS)
    return signing.dumps(
        {"uid": user.pk, "un": user.username},
        salt="admin_trusted_device",
        compress=True,
    )


def _verify_trust_token(token: str, user) -> bool:
    days = getattr(settings, "ADMIN_TRUSTED_DEVICE_DAYS", _TRUST_DAYS)
    try:
        data = signing.loads(
            token,
            salt="admin_trusted_device",
            max_age=days * 86400,
        )
        return data.get("uid") == user.pk and data.get("un") == user.username
    except signing.BadSignature:
        return False


def _is_trusted_device(request, user) -> bool:
    token = request.COOKIES.get(_TRUST_COOKIE, "")
    return bool(token and _verify_trust_token(token, user))


def _set_trust_cookie(response, user) -> None:
    days = getattr(settings, "ADMIN_TRUSTED_DEVICE_DAYS", _TRUST_DAYS)
    response.set_cookie(
        _TRUST_COOKIE,
        _make_trust_token(user),
        max_age=days * 86400,
        httponly=True,
        secure=getattr(settings, "SESSION_COOKIE_SECURE", False),
        samesite="Lax",
    )


def _delete_trust_cookie(response) -> None:
    response.delete_cookie(_TRUST_COOKIE)


def _otp_cache_key(user_id: int) -> str:
    return f"admin_otp:{user_id}"


def _hash_otp(code: str) -> str:
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def _generate_and_store_otp(user) -> str:
    code = f"{secrets.randbelow(1_000_000):06d}"
    cache.set(
        _otp_cache_key(user.pk),
        {
            "code_hash": _hash_otp(code),
            "attempts": 0,
            "last_sent": time.time(),
        },
        timeout=getattr(settings, "ADMIN_OTP_TTL_SECONDS", 300),
    )
    return code


def _send_otp_email(user, code: str) -> bool:
    if not user.email:
        logger.error("Cannot send admin OTP: user %s has no email on file.", user.pk)
        return False

    ctx = {
        "user": user,
        "code": code,
        "ttl_minutes": max(1, getattr(settings, "ADMIN_OTP_TTL_SECONDS", 300) // 60),
    }
    subject = "Your HCLLP admin login code"
    text_body = render_to_string("admin_panel/emails/otp_code.txt", ctx)
    html_body = render_to_string("admin_panel/emails/otp_code.html", ctx)

    # Local-dev convenience ONLY: surface the code on the server console so
    # testing doesn't require a working mailbox. Uses print() (stdout) — never
    # the logging system — so the OTP is never written to a persistent log
    # file. In production (DEBUG=False) this does nothing at all.
    if getattr(settings, "DEBUG", False):
        print(f"[DEV] Admin OTP for {user.username}: {ctx['code']}")

    try:
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_body,
            from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
            to=[user.email],
        )
        msg.attach_alternative(html_body, "text/html")
        msg.send(fail_silently=False)
        return True
    except Exception:
        logger.exception("Failed to send admin OTP email to %s", user.email)
        return False


def _get_admin_namespace(request) -> str:
    """Detect which admin site is calling: 'admin_panel' or 'secured_admin'."""
    match = request.resolver_match
    if match and match.namespace:
        return match.namespace
    return "admin_panel"  # default to custom admin panel


def _get_dashboard_url(request) -> str:
    """Get the correct dashboard/index URL based on which admin site is calling."""
    namespace = _get_admin_namespace(request)
    if namespace == "secured_admin":
        return f"{namespace}:index"  # Django admin uses 'index' not 'dashboard'
    return f"{namespace}:dashboard"  # Custom admin panel uses 'dashboard'


@require_http_methods(["GET", "POST"])
def admin_login(request):
    namespace = _get_admin_namespace(request)
    dashboard_name = _get_dashboard_url(request)
    otp_name = f"{namespace}:otp_verify"

    if _is_staff(request.user) and request.session.get("admin_2fa_verified"):
        return redirect(dashboard_name)

    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        password = request.POST.get("password") or ""
        user = authenticate(request, username=username, password=password)
        if user is None or not _is_staff(user):
            messages.error(request, "Invalid credentials or not authorized.")
        elif _is_trusted_device(request, user):
            # Trusted device — skip OTP, log straight in
            user.backend = "django.contrib.auth.backends.ModelBackend"
            login(request, user)
            request.session["admin_2fa_verified"] = True
            request.session["authenticated"] = True
            return redirect(dashboard_name)
        else:
            code = _generate_and_store_otp(user)
            sent = _send_otp_email(user, code)
            if not sent:
                cache.delete(_otp_cache_key(user.pk))
                messages.error(
                    request,
                    "Could not send the verification code. Please contact the site administrator.",
                )
                return render(request, "admin_panel/auth/login.html")

            request.session["pending_2fa_user_id"] = user.pk
            request.session["pending_2fa_started"] = time.time()
            masked = _mask_email(user.email)
            messages.info(request, f"We've emailed a 6-digit verification code to {masked}.")
            return redirect(otp_name)

    return render(request, "admin_panel/auth/login.html")


def _mask_email(email: str) -> str:
    if not email or "@" not in email:
        return "your inbox"
    name, _, domain = email.partition("@")
    if len(name) <= 2:
        masked_name = name[0] + "*"
    else:
        masked_name = name[0] + "*" * (len(name) - 2) + name[-1]
    return f"{masked_name}@{domain}"


@require_http_methods(["GET", "POST"])
def admin_otp_verify(request):
    namespace = _get_admin_namespace(request)
    dashboard_name = _get_dashboard_url(request)
    login_name = f"{namespace}:login"

    if _is_staff(request.user) and request.session.get("admin_2fa_verified"):
        return redirect(dashboard_name)

    user_id = request.session.get("pending_2fa_user_id")
    if not user_id:
        return redirect(login_name)

    User = get_user_model()
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        _clear_pending_2fa(request)
        return redirect(login_name)

    if not _is_staff(user):
        _clear_pending_2fa(request)
        return redirect(login_name)

    masked_email = _mask_email(user.email)

    if request.method == "POST":
        action = request.POST.get("action", "verify")

        if action == "resend":
            return _handle_otp_resend(request, user, masked_email, namespace)

        submitted = (request.POST.get("code") or "").strip()
        record = cache.get(_otp_cache_key(user.pk))

        if not record:
            messages.error(request, "Your verification code has expired. Please sign in again.")
            _clear_pending_2fa(request)
            return redirect(login_name)

        max_attempts = getattr(settings, "ADMIN_OTP_MAX_ATTEMPTS", 3)
        if record["attempts"] >= max_attempts:
            cache.delete(_otp_cache_key(user.pk))
            _clear_pending_2fa(request)
            messages.error(request, "Too many incorrect codes. Please sign in again.")
            return redirect(login_name)

        if secrets.compare_digest(_hash_otp(submitted), record["code_hash"]):
            cache.delete(_otp_cache_key(user.pk))
            _clear_pending_2fa(request)
            user.backend = "django.contrib.auth.backends.ModelBackend"
            login(request, user)
            request.session["admin_2fa_verified"] = True
            request.session["authenticated"] = True
            response = redirect(dashboard_name)
            if request.POST.get("remember_device"):
                _set_trust_cookie(response, user)
            return response

        record["attempts"] += 1
        remaining_ttl = getattr(settings, "ADMIN_OTP_TTL_SECONDS", 300)
        cache.set(_otp_cache_key(user.pk), record, timeout=remaining_ttl)
        remaining = max_attempts - record["attempts"]
        if remaining > 0:
            messages.error(request, f"Incorrect code. {remaining} attempt(s) remaining.")
        else:
            cache.delete(_otp_cache_key(user.pk))
            _clear_pending_2fa(request)
            messages.error(request, "Too many incorrect codes. Please sign in again.")
            return redirect(login_name)

    return render(
        request,
        "admin_panel/auth/otp_verify.html",
        {"masked_email": masked_email},
    )


def _handle_otp_resend(request, user, masked_email, namespace="admin_panel"):
    otp_name = f"{namespace}:otp_verify"
    record = cache.get(_otp_cache_key(user.pk)) or {}
    cooldown = getattr(settings, "ADMIN_OTP_RESEND_COOLDOWN", 30)
    last_sent = record.get("last_sent", 0)
    now = time.time()
    if last_sent and (now - last_sent) < cooldown:
        wait = int(cooldown - (now - last_sent))
        messages.error(request, f"Please wait {wait}s before requesting another code.")
        return redirect(otp_name)

    code = _generate_and_store_otp(user)
    if _send_otp_email(user, code):
        messages.info(request, f"A new verification code has been sent to {masked_email}.")
    else:
        cache.delete(_otp_cache_key(user.pk))
        messages.error(request, "Could not send the verification code. Try again later.")
    return redirect(otp_name)


def _clear_pending_2fa(request) -> None:
    request.session.pop("pending_2fa_user_id", None)
    request.session.pop("pending_2fa_started", None)


def admin_logout(request):
    namespace = _get_admin_namespace(request)
    login_name = f"{namespace}:login"
    logout(request)
    response = redirect(login_name)
    _delete_trust_cookie(response)
    return response


@staff_required
def dashboard(request):
    context = {
        "active": "dashboard",
        "stats": {
            "total_services": Service.objects.count(),
            "dynamic_service_pages": GenericServicePage.objects.count(),
            "total_rfps": RFPSubmission.objects.count(),
            "financial_audit_pages": FinancialAuditPage.objects.count(),
            "sample_hero_slides": SampleHeroSlide.objects.count(),
            "sample_services": SampleService.objects.count(),
            "sample_blog_posts": SampleBlogPost.objects.count(),
        },
    }
    return render(request, "admin_panel/dashboard.html", context)


def _get_core_model(model_name: str):
    try:
        return apps.get_model("core", model_name)
    except LookupError as exc:
        raise Http404("Model not found") from exc


def _editable_field_names(model) -> list[str]:
    names: list[str] = []
    for field in model._meta.get_fields():
        # Only direct DB fields (skip reverse relations, m2m, etc.)
        if not getattr(field, "editable", False):
            continue
        if field.auto_created:
            continue
        if field.many_to_many or field.one_to_many:
            continue
        names.append(field.name)

    # Avoid editing PK manually in generic form.
    if model._meta.pk and model._meta.pk.name in names:
        names.remove(model._meta.pk.name)
    return names


@staff_required
@require_http_methods(["GET", "POST"])
def section_templates(request):
    kind = (request.GET.get("kind") or "legacy").strip().lower()
    model_name = (request.GET.get("model") or "").strip()

    legacy_models = [
        ("FinancialAuditPage", "Financial Audit"),
        ("EmployeeBenefitPlanAuditPage", "Employee Benefit Audit"),
        ("TaxPreparationPage", "Tax Preparation"),
        ("VirtualAuditPage", "Virtual Audit"),
        ("VirtualBookkeepingPage", "Virtual Bookkeeping"),
        ("VirtualBusinessManagerPage", "Virtual Business Manager"),
        ("VirtualCFOPage", "Virtual CFO"),
        ("VirtualFinancialControllerPage", "Financial Controller"),
        ("AccountingConsultingPage", "Accounting Consulting"),
        ("CyberSecurityPage", "Cyber Security"),
        ("SecurityPage", "Security"),
        ("ITSecurityAuditPage", "IT Security Audit"),
        ("InformationTechnologyPage", "Information Technology"),
        ("SageIntacctPage", "Sage Intacct"),
        ("SylogistPage", "Sylogist"),
        ("IndirectCostAutomationPage", "Indirect Cost Automation"),
        ("AccountingPoliciesPage", "Accounting Policies"),
        ("AccountingSoftwareImplementationPage", "Accounting Software Implementation"),
        ("AccountsPayableReceivablePage", "Accounts Payable & Receivable"),
        ("AuditPreparationPage", "Audit Preparation"),
        ("BusinessPersonalTaxPage", "Business & Personal Tax"),
        ("CasinoAuditPage", "Casino Audit"),
        ("CloudSecurityPage", "Cloud Security"),
        ("DisasterRecoveryPage", "Disaster Recovery"),
        ("EncryptionPage", "Encryption"),
        ("FinancialAccountingPage", "Financial Accounting"),
        ("FTRServicePage", "FTR Service"),
        ("GeneralLedgerReconstructionPage", "General Ledger Reconstruction"),
        ("GovernmentAuditPage", "Government Audit"),
        ("HRConsultingPage", "HR Consulting"),
        ("IncomeTaxPage", "Income Tax"),
        ("InformationSystemAuditPage", "Information System Audit"),
        ("InternalAuditPage", "Internal Audit"),
        ("InternationalTaxPage", "International Tax"),
        ("NetworkDefenseAuditPage", "Network Defense Audit"),
        ("NotForProfitTax990Page", "Not-for-Profit Tax (990)"),
        ("OutsourcedAccountingPage", "Outsourced Accounting"),
        ("OutsourcedAuditSupportPage", "Outsourced Audit Support"),
        ("OutsourcedBookkeepingPage", "Outsourced Bookkeeping"),
        ("OutsourcedTaxPreparationPage", "Outsourced Tax Preparation"),
        ("PayrollServicesPage", "Payroll Services"),
        ("PenetrationTestingPage", "Penetration Testing"),
        ("StateLocalTaxPage", "State & Local Tax"),
        ("TaxAccountingReportingStrategiesPage", "Tax Accounting & Reporting Strategies"),
        ("TaxPlanningPage", "Tax Planning"),
        ("UserEducationPage", "User Education"),
        ("WebVulnerabilitiesPage", "Web Vulnerabilities"),
    ]

    service_items = list(ServicePage.objects.filter(is_active=True).order_by("order", "name").values("id", "name", "slug"))

    if kind not in {"legacy", "items"}:
        kind = "legacy"

    if kind == "items":
        model_name = "ServicePage"

    if not model_name:
        if kind == "items":
            model_name = "ServicePage"
        else:
            model_name = legacy_models[0][0] if legacy_models else "ServicePage"

    model = _get_core_model(model_name)
    field_names = _editable_field_names(model)
    Form = modelform_factory(model, fields=field_names)

    selected_id = request.GET.get("id") or request.POST.get("selected_id")
    create_new = (request.GET.get("new") == "1") or (request.POST.get("create_new") == "1")

    instance = None
    if not create_new:
        if selected_id:
            try:
                instance = model.objects.filter(pk=int(selected_id)).first()
            except ValueError:
                instance = None
        if instance is None:
            instance = model.objects.first()

    if instance is None:
        instance = model()
        create_new = True

    if request.method == "POST":
        action = (request.POST.get("action") or "save").strip().lower()

        if action == "delete":
            if not getattr(instance, "pk", None):
                messages.error(request, "Nothing to delete.")
                return redirect(f"{reverse('admin_panel:section_templates')}?kind={kind}&model={model_name}")
            deleted_pk = instance.pk
            instance.delete()
            messages.success(request, f"{model._meta.verbose_name.title()} deleted successfully (#%s)." % deleted_pk)
            return redirect(f"{reverse('admin_panel:section_templates')}?kind={kind}&model={model_name}")

        form = Form(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            saved = form.save()
            messages.success(request, f"{model._meta.verbose_name.title()} updated successfully.")
            return redirect(f"{reverse('admin_panel:section_templates')}?kind={kind}&model={model_name}&id={saved.pk}")

        messages.error(request, "Please fix the errors below.")
    else:
        form = Form(instance=instance)

    context: dict[str, Any] = {
        "active": "section_templates",
        "kind": kind,
        "legacy_models": legacy_models,
        "service_items": service_items,
        "model_name": model_name,
        "model_verbose": model._meta.verbose_name_plural.title(),
        "form": form,
        "records": model.objects.all().order_by("-pk")[:200],
        "selected_id": getattr(instance, "pk", None),
        "create_new": create_new,
    }
    return render(request, "admin_panel/sections/section_templates.html", context)


@staff_required
@require_http_methods(["GET", "POST"])
def model_edit(request, model_name: str):
    """
    Generic editor for models in `core`.
    - Select a record via `?id=<pk>`
    - Create a new record via `?new=1`
    - Supports file fields via `multipart/form-data`.
    """
    model = _get_core_model(model_name)
    field_names = _editable_field_names(model)
    Form = modelform_factory(model, fields=field_names)

    selected_id = request.GET.get("id") or request.POST.get("selected_id")
    create_new = (request.GET.get("new") == "1") or (request.POST.get("create_new") == "1")

    instance = None
    if not create_new:
        if selected_id:
            try:
                instance = model.objects.filter(pk=int(selected_id)).first()
            except ValueError:
                instance = None
        if instance is None:
            instance = model.objects.first()

    if instance is None:
        instance = model()
        create_new = True

    if request.method == "POST":
        action = (request.POST.get("action") or "save").strip().lower()

        if action == "delete":
            if not getattr(instance, "pk", None):
                messages.error(request, "Nothing to delete.")
                return redirect("admin_panel:model_edit", model_name=model_name)
            deleted_pk = instance.pk
            instance.delete()
            messages.success(request, f"{model._meta.verbose_name.title()} deleted successfully (#%s)." % deleted_pk)
            return redirect("admin_panel:model_edit", model_name=model_name)

        form = Form(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            saved = form.save()
            messages.success(request, f"{model._meta.verbose_name.title()} updated successfully.")
            return redirect(f"{reverse('admin_panel:model_edit', args=[model_name])}?id={saved.pk}")

        messages.error(request, "Please fix the errors below.")
    else:
        form = Form(instance=instance)

    if model_name in _SAMPLE_MODELS:
        preview_url = reverse("sample_homepage_ui")
        preview_label = "Preview Sample Homepage"
    elif instance.pk and hasattr(instance, "get_absolute_url"):
        try:
            preview_url = instance.get_absolute_url()
        except Exception:
            preview_url = "/"
        preview_label = "View Page"
    else:
        preview_url = "/"
        preview_label = "View Site"

    context: dict[str, Any] = {
        "active": "model_edit",
        "model_name": model_name,
        "model_verbose": model._meta.verbose_name_plural.title(),
        "form": form,
        "records": model.objects.all().order_by("-pk")[:200],
        "selected_id": getattr(instance, "pk", None),
        "create_new": create_new,
        "preview_url": preview_url,
        "preview_label": preview_label,
    }
    return render(request, "admin_panel/sections/model_edit.html", context)


@staff_required
@require_http_methods(["GET"])
def rfp_submissions(request):
    """
    Table view for RFP submissions (filter + search + pagination).
    """
    q = (request.GET.get("q") or "").strip()
    status = (request.GET.get("status") or "").strip()

    qs = RFPSubmission.objects.all().order_by("-submitted_at")
    if status:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(
            Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(company__icontains=q)
            | Q(email__icontains=q)
        )

    paginator = Paginator(qs, 25)
    page_obj = paginator.get_page(request.GET.get("page") or 1)

    return render(
        request,
        "admin_panel/sections/rfp_submissions.html",
        {
            "active": "rfp_submissions",
            "q": q,
            "status": status,
            "statuses": RFPSubmission.STATUS_CHOICES,
            "page_obj": page_obj,
        },
    )


@staff_required
def search_index(request):
    items: list[dict[str, Any]] = []

    for nav in _nav_index():
        items.append(
            {
                "title": nav.title,
                "description": nav.description,
                "type": nav.type,
                "url": nav.url,
                "icon": nav.icon,
                "tags": nav.tags,
            }
        )

    for service in Service.objects.filter(is_active=True):
        items.append(
            {
                "title": service.title,
                "description": (service.description or "")[:120],
                "type": "Service",
                "url": reverse("admin_panel:model_edit", args=["Service"]),
                "icon": "fa-briefcase",
                "tags": ["service", service.title.lower()],
            }
        )

    for page in GenericServicePage.objects.filter(is_active=True).order_by("category", "order", "service_name")[:200]:
        items.append(
            {
                "title": page.service_name,
                "description": f"Legacy service template data ({page.slug})",
                "type": "Service Template",
                "url": f'{reverse("admin_panel:model_edit", args=["GenericServicePage"])}?id={page.pk}',
                "icon": "fa-wand-magic-sparkles",
                "tags": ["service", "legacy", (page.slug or "").lower()],
            }
        )

    items.append(
        {
            "title": "RFP Submissions",
            "description": "View all RFP submissions in a table",
            "type": "Page",
            "url": reverse("admin_panel:rfp_submissions"),
            "icon": "fa-envelope",
            "tags": ["rfp", "submissions", "leads"],
        }
    )

    return JsonResponse(items, safe=False)


@staff_required
@require_http_methods(["GET"])
def analytics(request):
    from core.models import VisitorLog, VisitorSession, ClickLog
    from django.utils import timezone
    from django.db.models import Count, Avg, Sum
    from django.db.models.functions import TruncDate
    from django.http import HttpResponse
    import datetime, csv

    days  = int(request.GET.get('days', 7))
    since = timezone.now() - datetime.timedelta(days=days)
    qs    = VisitorLog.objects.filter(timestamp__gte=since)
    qs_sessions = VisitorSession.objects.filter(first_seen__gte=since)

    # CSV export
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="analytics_{days}days.csv"'
        writer = csv.writer(response)
        writer.writerow(['Timestamp', 'IP', 'Country', 'City', 'State', 'Path', 'Device', 'Browser', 'OS', 'Referrer', 'Returning'])
        for row in qs.values_list('timestamp', 'ip_address', 'country', 'city', 'full_location', 'path', 'device_type', 'browser', 'os', 'referrer', 'is_returning').iterator():
            writer.writerow(row)
        return response

    # Daily visits
    daily = list(
        qs.annotate(day=TruncDate('timestamp'))
        .values('day').annotate(count=Count('id')).order_by('day')
    )

    # Top pages
    top_pages = list(
        qs.values('path').annotate(count=Count('id')).order_by('-count')[:10]
    )

    # Device breakdown
    devices = list(qs.values('device_type').annotate(count=Count('id')))

    # Top referrers
    top_referrers = list(
        qs.exclude(referrer='').values('referrer')
        .annotate(count=Count('id')).order_by('-count')[:10]
    )

    # Top countries — with link to visitor logs
    top_countries = list(
        qs.exclude(country='').values('country')
        .annotate(count=Count('id')).order_by('-count')[:10]
    )

    # Top cities
    top_cities = list(
        qs.exclude(city='').exclude(city='Localhost').values('city', 'country')
        .annotate(count=Count('id')).order_by('-count')[:10]
    )

    # Top states — extracted from full_location (format: "Country, State, City")
    top_states = list(
        qs.exclude(full_location='').exclude(full_location__startswith='Local')
        .values('full_location').annotate(count=Count('id')).order_by('-count')[:10]
    )

    # Returning vs new
    returning    = qs.filter(is_returning=True).count()
    new_visitors = qs.filter(is_returning=False).count()

    # Unique visitors (distinct IPs)
    unique_ips = qs.exclude(ip_address=None).values('ip_address').distinct().count()

    # Unique sessions
    unique_sessions = qs_sessions.count()

    # Bounce rate — sessions with only 1 page view
    bounce_count = qs_sessions.filter(page_count__lte=1).count()
    bounce_rate  = round((bounce_count / unique_sessions * 100) if unique_sessions else 0, 1)

    # Avg pages per session
    avg_pages = qs_sessions.aggregate(avg=Avg('page_count'))['avg'] or 0
    avg_pages = round(float(avg_pages), 1)

    # Top entry pages — first visit per session
    from django.db.models import Min
    entry_pages = list(
        qs.values('session_key').annotate(first_ts=Min('timestamp'))
        .values('path').annotate(count=Count('session_key')).order_by('-count')[:10]
    )

    # Top clicks
    top_clicks = list(
        ClickLog.objects.filter(timestamp__gte=since)
        .values('text', 'href', 'path').annotate(count=Count('id')).order_by('-count')[:10]
    )

    # Serialize dates for Chart.js
    for d in daily:
        d['day'] = str(d['day'])

    return render(request, 'admin_panel/sections/analytics.html', {
        'active':          'analytics',
        'days':            days,
        'total_visits':    qs.count(),
        'unique_ips':      unique_ips,
        'unique_sessions': unique_sessions,
        'returning':       returning,
        'new_visitors':    new_visitors,
        'bounce_rate':     bounce_rate,
        'avg_pages':       avg_pages,
        'daily':           daily,
        'top_pages':       top_pages,
        'devices':         devices,
        'top_referrers':   top_referrers,
        'top_countries':   top_countries,
        'top_cities':      top_cities,
        'top_states':      top_states,
        'top_clicks':      top_clicks,
        'entry_pages':     entry_pages,
    })


@staff_required
@require_http_methods(["GET"])
def visitor_logs(request):
    from core.models import VisitorLog
    q      = (request.GET.get("q") or "").strip()
    method = (request.GET.get("method") or "").strip()

    qs = VisitorLog.objects.all()
    if q:
        qs = qs.filter(
            Q(ip_address__icontains=q) |
            Q(country__icontains=q) |
            Q(city__icontains=q) |
            Q(full_location__icontains=q) |
            Q(path__icontains=q) |
            Q(referrer__icontains=q) |
            Q(user_agent__icontains=q)
        )
    if method:
        qs = qs.filter(method=method)

    paginator = Paginator(qs, 50)
    page_obj  = paginator.get_page(request.GET.get("page") or 1)

    return render(request, "admin_panel/sections/visitor_logs.html", {
        "active":   "visitor_logs",
        "q":        q,
        "method":   method,
        "page_obj": page_obj,
        "total":    qs.count(),
    })


@staff_required
@require_http_methods(["GET"])
def click_logs(request):
    from core.models import ClickLog
    q = (request.GET.get("q") or "").strip()
    qs = ClickLog.objects.all()
    if q:
        qs = qs.filter(
            Q(text__icontains=q) | Q(path__icontains=q) |
            Q(ip_address__icontains=q) | Q(href__icontains=q)
        )
    paginator = Paginator(qs, 50)
    page_obj  = paginator.get_page(request.GET.get("page") or 1)
    return render(request, "admin_panel/sections/click_logs.html", {
        "active":   "click_logs",
        "q":        q,
        "page_obj": page_obj,
        "total":    qs.count(),
    })


@staff_required
@require_http_methods(["GET"])
def visitor_sessions(request):
    from core.models import VisitorSession
    q           = (request.GET.get("q") or "").strip()
    filter_type = (request.GET.get("filter") or "all").strip()  # all | converted | anonymous

    qs = VisitorSession.objects.select_related('contact').prefetch_related('page_visits')

    if q:
        qs = qs.filter(
            Q(ip_address__icontains=q) |
            Q(country__icontains=q) |
            Q(city__icontains=q) |
            Q(session_key__icontains=q) |
            Q(contact__first_name__icontains=q) |
            Q(contact__last_name__icontains=q) |
            Q(contact__email__icontains=q) |
            Q(contact__phone__icontains=q)
        )

    if filter_type == 'converted':
        qs = qs.exclude(contact__isnull=True)
    elif filter_type == 'anonymous':
        qs = qs.filter(contact__isnull=True)

    total_converted  = VisitorSession.objects.exclude(contact__isnull=True).count()
    total_anonymous  = VisitorSession.objects.filter(contact__isnull=True).count()

    paginator = Paginator(qs, 40)
    page_obj  = paginator.get_page(request.GET.get("page") or 1)

    return render(request, "admin_panel/sections/visitor_sessions.html", {
        "active":           "visitor_sessions",
        "q":                q,
        "filter_type":      filter_type,
        "page_obj":         page_obj,
        "total":            qs.count(),
        "total_converted":  total_converted,
        "total_anonymous":  total_anonymous,
    })


@staff_required
@require_http_methods(["GET"])
def visitor_session_detail(request, pk):
    from core.models import VisitorSession
    session = get_object_or_404(
        VisitorSession.objects.select_related('contact').prefetch_related('page_visits'),
        pk=pk,
    )
    page_visits = session.page_visits.order_by('timestamp')
    return render(request, "admin_panel/sections/visitor_session_detail.html", {
        "active":      "visitor_sessions",
        "vs":          session,
        "page_visits": page_visits,
    })
