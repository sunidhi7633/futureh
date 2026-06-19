from django.contrib import admin

from .models import ChatLead, ChatMessage, ChatSession


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = ('role', 'content', 'timestamp')
    ordering = ('timestamp',)
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('session_id', 'message_count', 'first_message_preview', 'created_at', 'updated_at')
    list_filter = ('created_at',)
    search_fields = ('session_id',)
    readonly_fields = ('session_id', 'created_at', 'updated_at')
    ordering = ('-created_at',)
    inlines = [ChatMessageInline]

    def message_count(self, obj):
        return obj.messages.count()
    message_count.short_description = 'Messages'

    def first_message_preview(self, obj):
        first = obj.messages.filter(role='user').order_by('timestamp').first()
        if first:
            return first.content[:80] + ('...' if len(first.content) > 80 else '')
        return '—'
    first_message_preview.short_description = 'First User Message'


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('session', 'role', 'short_content', 'timestamp')
    list_filter = ('role', 'timestamp')
    search_fields = ('content', 'session__session_id')
    readonly_fields = ('session', 'role', 'content', 'timestamp')
    ordering = ('-timestamp',)

    def short_content(self, obj):
        return obj.content[:100] + ('...' if len(obj.content) > 100 else '')
    short_content.short_description = 'Message'

    def has_add_permission(self, request):
        return False


@admin.register(ChatLead)
class ChatLeadAdmin(admin.ModelAdmin):
    list_display = ('contact_info', 'service', 'message_preview', 'created_at')
    list_filter = ('service', 'created_at')
    search_fields = ('email', 'phone', 'message')
    readonly_fields = ('session', 'email', 'phone', 'service', 'message', 'created_at')
    ordering = ('-created_at',)

    def contact_info(self, obj):
        return obj.email or obj.phone or '—'
    contact_info.short_description = 'Email / Phone'

    def message_preview(self, obj):
        return obj.message[:80] + ('...' if len(obj.message) > 80 else '')
    message_preview.short_description = 'Message'

    def has_add_permission(self, request):
        return False
