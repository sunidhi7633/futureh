from __future__ import annotations

from django.db import models
from django.utils.text import slugify
from ckeditor_uploader.fields import RichTextUploadingField


class DynamicService(models.Model):
    CATEGORY_AUDIT = 'auditing-assurance'
    CATEGORY_ACCOUNTING = 'accounting-services'
    CATEGORY_TAX = 'tax-services'
    CATEGORY_IT = 'it-services'
    CATEGORY_OTHER = 'other'

    CATEGORY_CHOICES = [
        (CATEGORY_AUDIT,       'Auditing & Assurance'),
        (CATEGORY_ACCOUNTING,  'Accounting Services'),
        (CATEGORY_TAX,         'Tax Services'),
        (CATEGORY_IT,          'IT Services'),
        (CATEGORY_OTHER,       'Other'),
    ]

    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    category = models.CharField(
        max_length=30, choices=CATEGORY_CHOICES,
        default=CATEGORY_OTHER, db_index=True,
        help_text='Service category shown on the category listing page',
    )
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use service name.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Dynamic Service'
        verbose_name_plural = 'Dynamic Services'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('service_detail', kwargs={'slug': self.slug})


class ServiceHero(models.Model):
    MEDIA_CHOICES = [('image', 'Image'), ('video', 'Video')]
    service = models.OneToOneField(DynamicService, on_delete=models.CASCADE, related_name='hero')
    title = models.CharField(max_length=300, blank=True)
    subtitle = models.CharField(max_length=400, blank=True)
    description = models.TextField(blank=True)
    media_type = models.CharField(max_length=10, choices=MEDIA_CHOICES, default='image')
    image     = models.ImageField(upload_to='services/hero/', blank=True, null=True)
    image_alt   = models.CharField(max_length=200, blank=True, help_text='Alt text for the hero image (for SEO and accessibility)')
    video_url   = models.URLField(blank=True, help_text='YouTube embed URL e.g. https://www.youtube.com/embed/VIDEO_ID')
    video_file  = models.FileField(upload_to='services/hero/videos/', blank=True, null=True)
    video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the hero video (used as title= on the iframe/video element)')
    button_text = models.CharField(max_length=100, blank=True, default='Learn More')
    button_link = models.CharField(max_length=300, blank=True, default='#contact')

    def __str__(self):
        return f'Hero — {self.service.name}'


class ServiceContentSection(models.Model):
    MEDIA_CHOICES = [('image', 'Image'), ('video', 'Video')]
    POSITION_CHOICES = [('left', 'Media Left'), ('right', 'Media Right')]
    service = models.ForeignKey(DynamicService, on_delete=models.CASCADE, related_name='content_sections')
    title = models.CharField(max_length=300)
    subtitle = models.CharField(max_length=400, blank=True)
    description = RichTextUploadingField(config_name='news_body', blank=True)
    media_type = models.CharField(max_length=10, choices=MEDIA_CHOICES, default='image')
    image     = models.ImageField(upload_to='services/sections/', blank=True, null=True)
    image_alt   = models.CharField(max_length=200, blank=True, help_text='Alt text for the section image (for SEO and accessibility)')
    video_url   = models.URLField(blank=True)
    video_file  = models.FileField(upload_to='services/sections/videos/', blank=True, null=True)
    video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the section video (used as title= on the iframe/video element)')
    media_position = models.CharField(max_length=10, choices=POSITION_CHOICES, default='right')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f'{self.service.name} — {self.title}'


class ServiceRichContent(models.Model):
    MEDIA_CHOICES = [('none', 'No Media'), ('image', 'Image'), ('video_url', 'Video URL'), ('video_file', 'Video File')]
    POSITION_CHOICES = [('left', 'Media Left'), ('right', 'Media Right')]
    service = models.ForeignKey(DynamicService, on_delete=models.CASCADE, related_name='rich_sections')
    title = models.CharField(max_length=300, blank=True)
    subtitle = models.CharField(max_length=400, blank=True)
    media_type = models.CharField(max_length=15, choices=MEDIA_CHOICES, default='none', blank=True)
    image     = models.ImageField(upload_to='services/rich/', blank=True, null=True)
    image_alt   = models.CharField(max_length=200, blank=True, help_text='Alt text for the content image (for SEO and accessibility)')
    video_url   = models.URLField(blank=True, help_text='YouTube embed URL e.g. https://www.youtube.com/embed/VIDEO_ID')
    video_file  = models.FileField(upload_to='services/rich/videos/', blank=True, null=True)
    video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the video (used as title= on the iframe/video element)')
    media_position = models.CharField(max_length=10, choices=POSITION_CHOICES, default='right')
    content = RichTextUploadingField(config_name='news_body', blank=True, help_text='Rich content with embedded images/videos')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f'Rich Section — {self.service.name} ({self.order})'


class ServiceSliderItem(models.Model):
    service = models.ForeignKey(DynamicService, on_delete=models.CASCADE, related_name='slider_items')
    icon = models.CharField(max_length=80, blank=True, default='fas fa-star', help_text='Font Awesome class e.g. fas fa-star')
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    description = RichTextUploadingField(config_name='news_body', blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f'{self.service.name} — {self.title}'


class ServiceFAQ(models.Model):
    service = models.ForeignKey(DynamicService, on_delete=models.CASCADE, related_name='faqs')
    question = models.CharField(max_length=500)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f'{self.service.name} — {self.question[:60]}'
