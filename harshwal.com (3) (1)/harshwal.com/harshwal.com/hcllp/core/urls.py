from django.urls import path
from django.views.generic import RedirectView

from admin_ui import views as admin_views

from . import views

urlpatterns = [
    # path("", views.home, name="home"),
    path("", views.sample_homepage_ui, name="sample_homepage_ui"),
    path("track-click/", views.track_click, name="track_click"),
    path("submit-rfp/", views.submit_rfp, name="submit_rfp"),
    path("about/", views.about_us_view, name="about_us"),
    
    path("services/", views.services_index, name="services_index"),
    path("services/category/<slug:category_slug>/", views.service_category, name="service_category"),
    path("services/<slug:slug>/", views.service_detail, name="service_detail"),

    path("section-templates/", admin_views.section_templates, name="section_templates"),
    # ── Blogs (canonical URLs) ────────────────────────────────────────────────
    path("blogs/", views.news_list, name="blogs_list"),
    path("blogs/<slug:slug>/", views.news_detail, name="blogs_detail"),
    # ── Legacy news/ URLs → redirect to blogs/ ────────────────────────────────
    path("news/", RedirectView.as_view(pattern_name='blogs_list', permanent=True), name="news_list"),
    path("news/<slug:slug>/", RedirectView.as_view(pattern_name='blogs_detail', permanent=True), name="news_detail"),
]

