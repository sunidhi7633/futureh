from django.urls import path

from . import views
from . import industry_views
from . import news_views
from . import contact_views
from . import career_views
from . import team_views
from . import gsa_views
from . import service_views
from . import footer_views

app_name = "admin_panel"


urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("login/", views.admin_login, name="login"),
    path("otp/", views.admin_otp_verify, name="otp_verify"),
    path("logout/", views.admin_logout, name="logout"),
    path("section-templates/", views.section_templates, name="section_templates"),
    # Generic model editor (single-instance models)
    path("edit/<str:model_name>/", views.model_edit, name="model_edit"),
    # Data views
    path("rfp-submissions/", views.rfp_submissions, name="rfp_submissions"),
    path("visitor-logs/", views.visitor_logs, name="visitor_logs"),
    path("click-logs/", views.click_logs, name="click_logs"),
    path("visitor-sessions/", views.visitor_sessions, name="visitor_sessions"),
    path("visitor-sessions/<int:pk>/", views.visitor_session_detail, name="visitor_session_detail"),
    path("analytics/", views.analytics, name="analytics"),
    # API endpoints
    path("api/search-index/", views.search_index, name="search_index"),
    # ── Industries custom CRUD ────────────────────────────────────────────────
    path("industries/", industry_views.industry_list, name="industry_list"),
    path("industries/add/", industry_views.industry_create, name="industry_create"),
    path("industries/<int:pk>/edit/", industry_views.industry_edit, name="industry_edit"),
    path("industries/<int:pk>/delete/", industry_views.industry_delete, name="industry_delete"),
    # ── News custom CRUD ──────────────────────────────────────────────────────
    path("news/", news_views.news_list, name="news_list"),
    path("news/add/", news_views.news_create, name="news_create"),
    path("news/<int:pk>/edit/", news_views.news_edit, name="news_edit"),
    path("news/<int:pk>/delete/", news_views.news_delete, name="news_delete"),
    path("news/settings/", news_views.news_settings, name="news_settings"),
    # ── Contact CRUD ─────────────────────────────────────────────────────────────
    path("contact/", contact_views.contact_submissions, name="contact_submissions"),
    path("contact/<int:pk>/", contact_views.contact_submission_detail, name="contact_submission_detail"),
    path("contact/settings/", contact_views.contact_settings, name="contact_settings"),
    path("contact/offices/", contact_views.office_list, name="office_list"),
    path("contact/offices/add/", contact_views.office_add, name="office_add"),
    path("contact/offices/<int:pk>/edit/", contact_views.office_edit, name="office_edit"),
    path("contact/offices/<int:pk>/delete/", contact_views.office_delete, name="office_delete"),
    path("contact/chat-leads/", contact_views.chat_leads, name="chat_leads"),
    path("contact/chatbot-analytics/", contact_views.chatbot_analytics, name="chatbot_analytics"),
    # ── Careers custom CRUD ───────────────────────────────────────────────────
    path("careers/hero/", career_views.career_hero, name="career_hero"),
    path("careers/rich/", career_views.career_rich_list, name="career_rich_list"),
    path("careers/rich/add/", career_views.career_rich_add, name="career_rich_add"),
    path("careers/rich/<int:pk>/edit/", career_views.career_rich_edit, name="career_rich_edit"),
    path("careers/rich/<int:pk>/delete/", career_views.career_rich_delete, name="career_rich_delete"),
    path("careers/why/", career_views.career_why_list, name="career_why_list"),
    path("careers/why/add/", career_views.career_why_add, name="career_why_add"),
    path("careers/why/<int:pk>/edit/", career_views.career_why_edit, name="career_why_edit"),
    path("careers/why/<int:pk>/delete/", career_views.career_why_delete, name="career_why_delete"),
    path("careers/jobs/", career_views.career_job_list, name="career_job_list"),
    path("careers/jobs/add/", career_views.career_job_add, name="career_job_add"),
    path("careers/jobs/<int:pk>/edit/", career_views.career_job_edit, name="career_job_edit"),
    path("careers/jobs/<int:pk>/delete/", career_views.career_job_delete, name="career_job_delete"),
    path("careers/slider/", career_views.career_slider_list, name="career_slider_list"),
    path("careers/slider/add/", career_views.career_slider_add, name="career_slider_add"),
    path("careers/slider/<int:pk>/edit/", career_views.career_slider_edit, name="career_slider_edit"),
    path("careers/slider/<int:pk>/delete/", career_views.career_slider_delete, name="career_slider_delete"),
    # ── Our Team custom CRUD ──────────────────────────────────────────────────
    path("team/hero/", team_views.team_hero, name="team_hero"),
    path("team/members/", team_views.team_member_list, name="team_member_list"),
    path("team/members/add/", team_views.team_member_add, name="team_member_add"),
    path("team/members/<int:pk>/edit/", team_views.team_member_edit, name="team_member_edit"),
    path("team/members/<int:pk>/delete/", team_views.team_member_delete, name="team_member_delete"),
    path("team/grid/", team_views.team_grid_list, name="team_grid_list"),
    path("team/grid/add/", team_views.team_grid_add, name="team_grid_add"),
    path("team/grid/<int:pk>/edit/", team_views.team_grid_edit, name="team_grid_edit"),
    path("team/grid/<int:pk>/delete/", team_views.team_grid_delete, name="team_grid_delete"),
    path("team/drive-settings/", team_views.drive_section_settings, name="drive_section_settings"),
    # ── GSA PSS Contract ──────────────────────────────────────────────────────
    path("gsa/hero/", gsa_views.gsa_hero, name="gsa_hero"),
    path("gsa/main-content/", gsa_views.gsa_main_content, name="gsa_main_content"),
    path("gsa/pricing/", gsa_views.gsa_pricing, name="gsa_pricing"),
    path("gsa/labor/", gsa_views.gsa_labor_list, name="gsa_labor_list"),
    path("gsa/labor/group/add/", gsa_views.gsa_labor_group_add, name="gsa_labor_group_add"),
    path("gsa/labor/group/<int:pk>/edit/", gsa_views.gsa_labor_group_edit, name="gsa_labor_group_edit"),
    path("gsa/labor/group/<int:pk>/delete/", gsa_views.gsa_labor_group_delete, name="gsa_labor_group_delete"),
    path("gsa/labor/group/<int:group_pk>/field/add/", gsa_views.gsa_labor_field_add, name="gsa_labor_field_add"),
    path("gsa/labor/field/<int:pk>/edit/", gsa_views.gsa_labor_field_edit, name="gsa_labor_field_edit"),
    path("gsa/labor/field/<int:pk>/delete/", gsa_views.gsa_labor_field_delete, name="gsa_labor_field_delete"),
    # ── Dynamic Services CRUD ─────────────────────────────────────────────────
    path("services/", service_views.service_list, name="service_list"),
    path("services/add/", service_views.service_add, name="service_add"),
    path("services/<int:pk>/", service_views.service_edit, name="service_edit"),
    path("services/<int:pk>/delete/", service_views.service_delete, name="service_delete"),
    path("services/<int:pk>/hero/", service_views.service_hero_edit, name="service_hero_edit"),
    path("services/<int:pk>/sections/add/", service_views.service_section_add, name="service_section_add"),
    path("services/<int:pk>/sections/<int:section_pk>/edit/", service_views.service_section_edit, name="service_section_edit"),
    path("services/<int:pk>/sections/<int:section_pk>/delete/", service_views.service_section_delete, name="service_section_delete"),
    path("services/<int:pk>/rich/add/", service_views.service_rich_add, name="service_rich_add"),
    path("services/<int:pk>/rich/<int:rich_pk>/edit/", service_views.service_rich_edit, name="service_rich_edit"),
    path("services/<int:pk>/rich/<int:rich_pk>/delete/", service_views.service_rich_delete, name="service_rich_delete"),
    path("services/<int:pk>/slider/add/", service_views.service_slider_add, name="service_slider_add"),
    path("services/<int:pk>/slider/<int:item_pk>/edit/", service_views.service_slider_edit, name="service_slider_edit"),
    path("services/<int:pk>/slider/<int:item_pk>/delete/", service_views.service_slider_delete, name="service_slider_delete"),
    path("services/<int:pk>/faq/add/", service_views.service_faq_add, name="service_faq_add"),
    path("services/<int:pk>/faq/<int:faq_pk>/edit/", service_views.service_faq_edit, name="service_faq_edit"),
    path("services/<int:pk>/faq/<int:faq_pk>/delete/", service_views.service_faq_delete, name="service_faq_delete"),
    # ── Footer Pages (Privacy Policy & Terms of Use) ──────────────────────────
    path("footer/<str:page_type>/hero/", footer_views.footer_hero, name="footer_hero"),
    path("footer/<str:page_type>/sections/", footer_views.footer_section_list, name="footer_section_list"),
    path("footer/<str:page_type>/sections/add/", footer_views.footer_section_add, name="footer_section_add"),
    path("footer/<str:page_type>/sections/<int:pk>/edit/", footer_views.footer_section_edit, name="footer_section_edit"),
    path("footer/<str:page_type>/sections/<int:pk>/delete/", footer_views.footer_section_delete, name="footer_section_delete"),
]

