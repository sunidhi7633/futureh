from django.urls import path
from . import views

urlpatterns = [
    path('', views.gsa_page, name='gsa_contract'),
]
