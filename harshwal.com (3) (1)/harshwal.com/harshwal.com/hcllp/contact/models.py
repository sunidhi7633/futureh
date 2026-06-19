from django.db import models
from django.utils import timezone


class ContactPageSettings(models.Model):
    MEDIA_TYPE_CHOICES = [
        ('image',      'Background Image'),
        ('video_file', 'Uploaded Video File (MP4)'),
        ('video_url',  'Video Embed URL (YouTube / Vimeo)'),
    ]

    hero_title = models.CharField(max_length=200, default='Contact Us')
    hero_subtitle = models.TextField(blank=True, default="We're here to help — reach out and our team will get back to you shortly.")
    hero_background = models.ImageField(upload_to='contact/hero/', blank=True, null=True)
    hero_background_alt = models.CharField(max_length=200, blank=True, help_text='Alt text for the hero background image (for SEO and accessibility)')
    hero_height = models.CharField(
        max_length=20,
        choices=[
            ('100vh', 'Full Screen (100vh)'),
            ('70vh',  'Large (70vh)'),
            ('500px', 'Medium (500px)'),
            ('400px', 'Compact (400px)'),
        ],
        default='500px',
    )
    hero_media_type = models.CharField(max_length=12, choices=MEDIA_TYPE_CHOICES, default='image')
    hero_video_file  = models.FileField(upload_to='contact/hero/videos/', blank=True, null=True,
                                        help_text='Upload an MP4 video to use as hero background.')
    hero_video_url   = models.URLField(blank=True,
                                       help_text='YouTube or Vimeo embed URL (e.g. https://www.youtube.com/embed/VIDEO_ID)')
    hero_video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the hero video (used as title= on the iframe/video element)')
    notification_email = models.EmailField(
        default='mkt@harshwal.com',
        help_text='Email address that receives new contact form submissions.',
    )

    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")

    class Meta:
        verbose_name = 'Contact Page Settings'
        verbose_name_plural = 'Contact Page Settings'

    def __str__(self):
        return 'Contact Page Settings'

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def video_embed_url(self):
        url = (self.hero_video_url or '').strip()
        if not url:
            return ''
        sep = '&' if '?' in url else '?'
        if 'youtube.com/embed/' in url:
            vid = url.split('/embed/')[-1].split('?')[0]
            return f"{url}{sep}autoplay=1&mute=1&loop=1&playlist={vid}&controls=0&rel=0&playsinline=1"
        if 'vimeo.com' in url:
            return f"{url}{sep}autoplay=1&muted=1&loop=1&background=1"
        return url


US_STATES = [
    ('AL', 'Alabama'), ('AK', 'Alaska'), ('AZ', 'Arizona'), ('AR', 'Arkansas'),
    ('CA', 'California'), ('CO', 'Colorado'), ('CT', 'Connecticut'), ('DE', 'Delaware'),
    ('FL', 'Florida'), ('GA', 'Georgia'), ('HI', 'Hawaii'), ('ID', 'Idaho'),
    ('IL', 'Illinois'), ('IN', 'Indiana'), ('IA', 'Iowa'), ('KS', 'Kansas'),
    ('KY', 'Kentucky'), ('LA', 'Louisiana'), ('ME', 'Maine'), ('MD', 'Maryland'),
    ('MA', 'Massachusetts'), ('MI', 'Michigan'), ('MN', 'Minnesota'), ('MS', 'Mississippi'),
    ('MO', 'Missouri'), ('MT', 'Montana'), ('NE', 'Nebraska'), ('NV', 'Nevada'),
    ('NH', 'New Hampshire'), ('NJ', 'New Jersey'), ('NM', 'New Mexico'), ('NY', 'New York'),
    ('NC', 'North Carolina'), ('ND', 'North Dakota'), ('OH', 'Ohio'), ('OK', 'Oklahoma'),
    ('OR', 'Oregon'), ('PA', 'Pennsylvania'), ('RI', 'Rhode Island'), ('SC', 'South Carolina'),
    ('SD', 'South Dakota'), ('TN', 'Tennessee'), ('TX', 'Texas'), ('UT', 'Utah'),
    ('VT', 'Vermont'), ('VA', 'Virginia'), ('WA', 'Washington'), ('WV', 'West Virginia'),
    ('WI', 'Wisconsin'), ('WY', 'Wyoming'),
]


class ContactSubmission(models.Model):
    first_name   = models.CharField(max_length=100)
    last_name    = models.CharField(max_length=100)
    job_title    = models.CharField(max_length=200)
    entity_name  = models.CharField(max_length=200)
    state        = models.CharField(max_length=2, choices=US_STATES)
    postal_code  = models.CharField(max_length=10)
    email        = models.EmailField()
    phone        = models.CharField(max_length=20)
    message      = models.TextField()
    submitted_at    = models.DateTimeField(default=timezone.now)
    is_read         = models.BooleanField(default=False)
    visitor_session = models.ForeignKey(
        'core.VisitorSession',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='contact_submissions',
    )

    class Meta:
        ordering = ['-submitted_at']
        verbose_name = 'Contact Submission'
        verbose_name_plural = 'Contact Submissions'

    def __str__(self):
        return f"{self.first_name} {self.last_name} — {self.email}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class OfficeLocation(models.Model):
    MEDIA_TYPE_CHOICES = [
        ('none',       'No Media'),
        ('image',      'Image'),
        ('video_file', 'Video File (MP4)'),
        ('video_url',  'Video Embed URL'),
        ('map',        'Embedded Map'),
    ]

    title         = models.CharField(max_length=200, help_text='Office name or area, e.g. "Los Angeles Office"')
    address       = models.TextField(help_text='Full mailing address')
    phone         = models.CharField(max_length=40, blank=True)
    opening_hours = models.CharField(max_length=120, blank=True, help_text='e.g. Mon–Fri: 9:00 AM')
    closing_hours = models.CharField(max_length=120, blank=True, help_text='e.g. 5:30 PM')

    media_type  = models.CharField(max_length=12, choices=MEDIA_TYPE_CHOICES, default='none')
    image       = models.ImageField(upload_to='contact/offices/', blank=True, null=True)
    image_alt   = models.CharField(max_length=200, blank=True, help_text='Alt text for the office image (for SEO and accessibility)')
    video_url   = models.URLField(blank=True, help_text='YouTube / Vimeo embed URL')
    video_file  = models.FileField(upload_to='contact/offices/videos/', blank=True, null=True)
    video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the office video (used as title= on the iframe/video element)')

    map_url       = models.URLField(max_length=10000, blank=True, help_text='Google Maps share URL — opens on "View on Map" click')
    map_embed_url = models.URLField(max_length=10000, blank=True, help_text='Google Maps embed URL (from Share → Embed a map)')

    order     = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'pk']
        verbose_name        = 'Office Location'
        verbose_name_plural = 'Office Locations'

    def __str__(self):
        return self.title
