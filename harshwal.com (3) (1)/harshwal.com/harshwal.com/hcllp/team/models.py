from django.db import models
from ckeditor_uploader.fields import RichTextUploadingField


class TeamPageSettings(models.Model):
    MEDIA_TYPE_CHOICES = [('image', 'Image'), ('video', 'Video')]
    hero_title    = models.CharField(max_length=200, default="Our Team")
    hero_subtitle = models.CharField(max_length=300, blank=True,
                                     default="Meet the experts behind Harshwal & Company")
    hero_media_type  = models.CharField(max_length=10, choices=MEDIA_TYPE_CHOICES, default='image')
    hero_image       = models.ImageField(upload_to='team/hero/', blank=True, null=True)
    hero_image_alt   = models.CharField(max_length=200, blank=True, help_text='Alt text for the hero background image (SEO & accessibility)')
    hero_video_url   = models.URLField(blank=True,
                                       help_text="YouTube embed URL e.g. https://www.youtube.com/embed/VIDEO_ID")
    hero_video_file  = models.FileField(upload_to='team/hero/videos/', blank=True, null=True)
    hero_video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the hero video (used as title= on the iframe/video element)')

    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")

    class Meta:
        verbose_name = "Team Page Settings"
        verbose_name_plural = "Team Page Settings"

    def __str__(self):
        return "Team Page Settings"


class TeamMember(models.Model):
    name        = models.CharField(max_length=200)
    position    = models.CharField(max_length=200)
    description = RichTextUploadingField(
        blank=True,
        config_name='news_body',
        help_text="Rich description — use toolbar to insert images or embed videos"
    )
    image     = models.ImageField(upload_to='team/members/')
    image_alt = models.CharField(max_length=200, blank=True, help_text='Alt text for the profile photo (for SEO and accessibility)')
    order     = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']
        verbose_name = "Team Member"
        verbose_name_plural = "Team Members"

    def __str__(self):
        return self.name


class TeamBottomGridItem(models.Model):
    icon        = models.CharField(max_length=80, blank=True, default='fas fa-star',
                                   help_text="Font Awesome class e.g. 'fas fa-hand-peace'")
    title       = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order       = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "What Drives Us Card"
        verbose_name_plural = "What Drives Us Cards"

    def __str__(self):
        return self.title


class DriveSectionSettings(models.Model):
    """Singleton — controls the 'What Drives Us' section header and CTA."""
    section_title    = models.CharField(max_length=200, default='What Drives Us')
    section_subtitle = models.CharField(max_length=300, blank=True,
                                        default='Our core values that shape everything we do')
    cta_heading      = models.CharField(max_length=200, default='Interested in joining the team?')
    cta_text         = models.TextField(blank=True,
                                        default="We're looking for people with integrity and a passion for excellence. If that resonates with you, we'd love to hear from you.")
    cta_button_label = models.CharField(max_length=100, default='Explore Careers')
    cta_button_link  = models.CharField(max_length=200, default='/careers/')

    class Meta:
        verbose_name = 'Drive Section Settings'
        verbose_name_plural = 'Drive Section Settings'

    def __str__(self):
        return 'What Drives Us Settings'

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
