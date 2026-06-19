from django.urls import path

from . import views

app_name = 'industries'

urlpatterns = [
    path('<slug:slug>/', views.industry_detail, name='industry_detail'),
]
