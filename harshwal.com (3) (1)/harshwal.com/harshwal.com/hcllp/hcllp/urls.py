from django.urls import path, re_path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponseNotFound
from hcllp.admin import secured_admin_site


def _admin_panel_gone(request, *args, **kwargs):
    return HttpResponseNotFound("Not found.")


urlpatterns = [
    # Django built-in admin — scrambled URL from DJANGO_ADMIN_PREFIX in .env
    # Uses custom 2FA OTP login instead of default Django login
    path(f'{settings.DJANGO_ADMIN_PREFIX}/', secured_admin_site.urls),
    # Block the well-known /admin/ path that bots probe
    re_path(r'^admin/', _admin_panel_gone),
    path('', include('core.urls')),
    path('contact/', include('contact.urls')),
    path('ckeditor/', include('ckeditor_uploader.urls')),
    path('chatbot/', include('chatbot.urls')),
    path('industries/', include('industries.urls')),
    path('careers/', include('careers.urls')),
    path('our-team/', include('team.urls')),
    path('gsa-pss-contract/', include('gsacontract.urls')),
    path('', include('footer.urls')),
    # Scrambled custom admin UI — prefix comes from ADMIN_URL_PREFIX in .env
    path(f'{settings.ADMIN_URL_PREFIX}/', include('admin_ui.urls')),
    # Block old predictable admin-panel path
    re_path(r'^admin-panel/', _admin_panel_gone),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
