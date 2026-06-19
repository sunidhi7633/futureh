from django.urls import path

from . import views

urlpatterns = [
    path('privacy-policy/',           views.footer_page, {'page_type': 'privacy'},    name='privacy_policy'),
    path('terms-of-use/',             views.footer_page, {'page_type': 'terms'},      name='terms_of_use'),
    path('membership-certification/', views.footer_page, {'page_type': 'membership'}, name='membership_certification'),
    path('services/auditing-assurance/',  views.footer_page, {'page_type': 'auditing'},   name='service_auditing'),
    path('services/accounting-services/', views.footer_page, {'page_type': 'accounting'}, name='service_accounting'),
    path('services/tax-services/',        views.footer_page, {'page_type': 'tax'},         name='service_tax'),
    path('services/it-services/',         views.footer_page, {'page_type': 'it'},          name='service_it'),
]
