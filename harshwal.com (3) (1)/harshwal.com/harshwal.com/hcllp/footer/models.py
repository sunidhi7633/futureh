from django.db import models
from ckeditor_uploader.fields import RichTextUploadingField


class FooterPage(models.Model):
    PAGE_TYPE_CHOICES = [
        ('privacy',    'Privacy Policy'),
        ('terms',      'Terms of Use'),
        ('membership', 'Membership & Certification'),
        ('auditing',   'Auditing & Assurance'),
        ('accounting', 'Accounting Services'),
        ('tax',        'Tax Services'),
        ('it',         'IT Services'),
    ]
    MEDIA_TYPE_CHOICES = [
        ('none',       'No Media'),
        ('image',      'Image'),
        ('video_file', 'Video File (MP4)'),
        ('video_url',  'Video Embed URL'),
    ]
    HEIGHT_CHOICES = [
        ('100vh', 'Full Screen (100vh)'),
        ('70vh',  'Large (70vh)'),
        ('500px', 'Medium (500px)'),
        ('400px', 'Compact (400px)'),
    ]

    page_type       = models.CharField(max_length=20, choices=PAGE_TYPE_CHOICES, unique=True)
    hero_title      = models.CharField(max_length=200, default='')
    hero_subtitle   = models.TextField(blank=True)
    hero_media_type = models.CharField(max_length=12, choices=MEDIA_TYPE_CHOICES, default='none')
    hero_image      = models.ImageField(upload_to='footer/hero/', blank=True, null=True)
    hero_image_alt   = models.CharField(max_length=200, blank=True, help_text='Alt text for the hero background image (SEO & accessibility)')
    hero_video_url   = models.URLField(blank=True)
    hero_video_file  = models.FileField(upload_to='footer/hero/videos/', blank=True, null=True)
    hero_video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the hero video (used as title= on the iframe/video element)')
    hero_height     = models.CharField(max_length=20, choices=HEIGHT_CHOICES, default='500px')

    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")

    class Meta:
        verbose_name        = 'Footer Page'
        verbose_name_plural = 'Footer Pages'

    def __str__(self):
        return self.get_page_type_display()

    @classmethod
    def get_or_create_page(cls, page_type):
        defaults = {
            'privacy':    {'hero_title': 'Privacy Policy',
                           'hero_subtitle': 'How we collect, use, and protect your information.'},
            'terms':      {'hero_title': 'Terms of Use',
                           'hero_subtitle': 'Please read these terms carefully before using our services.'},
            'membership': {'hero_title': 'Membership & Certification',
                           'hero_subtitle': 'Our professional memberships and certifications.'},
            'auditing':   {'hero_title': 'Auditing & Assurance',
                           'hero_subtitle': 'Independent, objective assurance services for organizations of all sizes.'},
            'accounting': {'hero_title': 'Accounting Services',
                           'hero_subtitle': 'Comprehensive accounting solutions tailored to your business needs.'},
            'tax':        {'hero_title': 'Tax Services',
                           'hero_subtitle': 'Strategic tax planning and compliance services for individuals and businesses.'},
            'it':         {'hero_title': 'IT Services',
                           'hero_subtitle': 'Technology solutions to secure, optimize, and grow your organization.'},
        }
        obj, _ = cls.objects.get_or_create(page_type=page_type, defaults=defaults.get(page_type, {}))
        return obj


class FooterSection(models.Model):
    MEDIA_TYPE_CHOICES = [
        ('none',       'No Media'),
        ('image',      'Image'),
        ('video_file', 'Video File (MP4)'),
        ('video_url',  'Video Embed URL'),
    ]
    POSITION_CHOICES = [
        ('left',  'Media Left'),
        ('right', 'Media Right'),
    ]

    page           = models.ForeignKey(FooterPage, on_delete=models.CASCADE, related_name='sections')
    title          = models.CharField(max_length=200, blank=True)
    description    = RichTextUploadingField(config_name='news_body', blank=True)
    media_type     = models.CharField(max_length=12, choices=MEDIA_TYPE_CHOICES, default='none')
    image          = models.ImageField(upload_to='footer/sections/', blank=True, null=True)
    image_alt   = models.CharField(max_length=200, blank=True, help_text='Alt text for the section image (for SEO and accessibility)')
    video_url   = models.URLField(blank=True)
    video_file  = models.FileField(upload_to='footer/sections/videos/', blank=True, null=True)
    video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the section video (used as title= on the iframe/video element)')
    media_position = models.CharField(max_length=10, choices=POSITION_CHOICES, default='left')
    order          = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering            = ['order', 'pk']
        verbose_name        = 'Footer Section'
        verbose_name_plural = 'Footer Sections'

    def __str__(self):
        return f"{self.page} — {self.title or f'Section {self.pk}'}"
