from django.urls import path

from . import views

app_name = 'admin_panel'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('api/search-index/', views.search_index, name='search_index'),
    path('about-section/', views.about_section, name='about_section'),
    path('services-section/', views.services_section, name='services_section'),
]
