from django.urls import path

from . import views


urlpatterns = [
    path('chat-widget/', views.chat_widget, name='chat_widget'),
    path('api/send-message/', views.send_message, name='send_message'),
    path('api/clear-session/', views.clear_session, name='clear_session'),
    path('api/process-faq/', views.process_faq, name='process_faq'),
]
