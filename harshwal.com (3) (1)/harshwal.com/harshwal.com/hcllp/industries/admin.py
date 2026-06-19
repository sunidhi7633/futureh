from django.contrib import admin
from django.utils.html import format_html

from .models import Industry, IndustryBlock, IndustryFAQ, IndustryNewsItem, IndustryProduct


class IndustryBlockInline(admin.TabularInline):
    model = IndustryBlock
    extra = 1
    fields = ['order', 'title', 'description', 'image']


class IndustryNewsInline(admin.TabularInline):
    model = IndustryNewsItem
    extra = 2
    fields = ['order', 'image', 'title', 'size', 'link']


class IndustryProductInline(admin.TabularInline):
    model = IndustryProduct
    extra = 1
    fields = ['order', 'title', 'media_type', 'image', 'video_url', 'button_text', 'button_link']


class IndustryFAQInline(admin.TabularInline):
    model = IndustryFAQ
    extra = 2
    fields = ['order', 'question', 'answer']


@admin.register(Industry)
class IndustryAdmin(admin.ModelAdmin):
    list_display = ['name', 'group', 'slug', 'order', 'is_active', 'preview_link']
    list_display_links = ['name']
    list_editable = ['order', 'is_active']
    list_filter = ['group', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name', 'hero_title']
    inlines = [IndustryBlockInline, IndustryNewsInline, IndustryProductInline, IndustryFAQInline]
    fieldsets = (
        ('Identity', {
            'fields': ('name', 'slug', 'group', 'is_active', 'order')
        }),
        ('Hero Section', {
            'fields': ('hero_image', 'hero_tag', 'hero_title', 'hero_subtitle'),
            'description': 'Content displayed in the full-screen hero at the top of the industry page.',
        }),
        ('Call to Action', {
            'fields': ('cta_title', 'cta_text', 'cta_button_text', 'cta_button_link'),
            'description': 'CTA banner shown at the bottom of the industry page.',
        }),
    )

    def preview_link(self, obj):
        url = obj.get_absolute_url()
        return format_html('<a href="{}" target="_blank" style="color:#0078d4;">Preview →</a>', url)
    preview_link.short_description = 'Preview'


@admin.register(IndustryBlock)
class IndustryBlockAdmin(admin.ModelAdmin):
    list_display = ['industry', 'title', 'order']
    list_filter = ['industry']
    list_editable = ['order']
    ordering = ['industry', 'order']


@admin.register(IndustryNewsItem)
class IndustryNewsItemAdmin(admin.ModelAdmin):
    list_display = ['industry', 'title', 'size', 'order']
    list_filter = ['industry', 'size']
    list_editable = ['order']
    ordering = ['industry', 'order']


@admin.register(IndustryProduct)
class IndustryProductAdmin(admin.ModelAdmin):
    list_display = ['industry', 'title', 'media_type', 'order']
    list_filter = ['industry', 'media_type']
    list_editable = ['order']
    ordering = ['industry', 'order']


@admin.register(IndustryFAQ)
class IndustryFAQAdmin(admin.ModelAdmin):
    list_display = ['industry', 'question', 'order']
    list_filter = ['industry']
    list_editable = ['order']
    ordering = ['industry', 'order']
