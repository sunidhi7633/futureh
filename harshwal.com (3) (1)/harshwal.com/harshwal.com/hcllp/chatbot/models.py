from django.db import models
from django.utils import timezone


class ChatSession(models.Model):
    session_id = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Session {self.session_id}"


class ChatMessage(models.Model):
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=[('user', 'User'), ('assistant', 'Assistant')])
    content = models.TextField()
    timestamp = models.DateTimeField(default=timezone.now)
    # Analytics fields — populated on user messages only
    detected_service = models.CharField(max_length=50, blank=True, default='')
    page_context = models.CharField(max_length=500, blank=True, default='')

    def __str__(self):
        return f"{self.role}: {self.content[:50]}"


class ChatLead(models.Model):
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='leads')
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    service = models.CharField(max_length=50, blank=True)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        contact = self.email or self.phone or 'unknown'
        return f"Lead: {contact} ({self.service or 'general'})"
