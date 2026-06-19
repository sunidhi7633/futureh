from django.db import models
from django.utils.text import slugify
from ckeditor.fields import RichTextField
from ckeditor_uploader.fields import RichTextUploadingField


class CareerPageSettings(models.Model):
    MEDIA_TYPE_CHOICES = [('image', 'Image'), ('video', 'Video')]
    hero_title = models.CharField(max_length=200, default="Career Opportunities at Harshwal")
    hero_subtitle = models.CharField(max_length=300, blank=True, default="Join Our Team")
    hero_description = models.TextField(blank=True)
    hero_media_type = models.CharField(max_length=10, choices=MEDIA_TYPE_CHOICES, default='image')
    hero_image = models.ImageField(upload_to='careers/hero/', blank=True, null=True)
    hero_image_alt = models.CharField(max_length=200, blank=True, help_text='Alt text for the hero background image (SEO & accessibility)')
    hero_video_url   = models.URLField(blank=True, help_text="YouTube embed URL e.g. https://www.youtube.com/embed/VIDEO_ID")
    hero_video_file  = models.FileField(upload_to='careers/hero/videos/', blank=True, null=True)
    hero_video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the hero video (used as title= on the iframe/video element)')

    # ── Contact / CTA section at bottom of Careers page ──────────────────
    contact_title    = models.CharField(max_length=200, blank=True, default="Ready to Join Our Team?")
    contact_subtitle = models.TextField(blank=True, default="Get in touch with us — we'd love to hear from you.")
    contact_bg_media_type = models.CharField(
        max_length=10, choices=[('image', 'Image'), ('video', 'Video')], default='image',
        verbose_name="Contact BG Media Type"
    )
    contact_bg_image      = models.ImageField(upload_to='careers/contact/', blank=True, null=True)
    contact_bg_image_alt  = models.CharField(max_length=200, blank=True, help_text='Alt text for the contact section background image')
    contact_bg_video_file  = models.FileField(upload_to='careers/contact/videos/', blank=True, null=True)
    contact_bg_video_url   = models.URLField(blank=True, help_text="YouTube embed URL for contact section background")
    contact_bg_video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the contact section video')

    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")

    class Meta:
        verbose_name = "Career Page Settings"
        verbose_name_plural = "Career Page Settings"

    def __str__(self):
        return "Career Page Settings"


class CareerRichContent(models.Model):
    MEDIA_CHOICES = [
        ('none', 'No Media'),
        ('image', 'Image'),
        ('video_url', 'Video URL'),
        ('video_file', 'Video File'),
    ]
    POSITION_CHOICES = [('left', 'Media Left'), ('right', 'Media Right')]

    title = models.CharField(max_length=300, blank=True)
    subtitle = models.CharField(max_length=400, blank=True)
    media_type = models.CharField(max_length=15, choices=MEDIA_CHOICES, default='none')
    image     = models.ImageField(upload_to='careers/rich/', blank=True, null=True)
    image_alt = models.CharField(max_length=200, blank=True, help_text='Alt text for the image (for SEO and accessibility)')
    video_url = models.URLField(blank=True, help_text='YouTube embed URL e.g. https://www.youtube.com/embed/VIDEO_ID')
    video_file    = models.FileField(upload_to='careers/rich/videos/', blank=True, null=True)
    video_title   = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the video (used as title= on the iframe/video element)')
    media_position = models.CharField(max_length=10, choices=POSITION_CHOICES, default='right')
    content = RichTextUploadingField(config_name='news_body', blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Career Rich Content"
        verbose_name_plural = "Career Rich Content Sections"

    def __str__(self):
        return self.title or f'Rich Section {self.order}'


class CareerSliderItem(models.Model):
    image     = models.ImageField(upload_to='careers/slider/')
    image_alt = models.CharField(max_length=200, blank=True, help_text='Alt text for the slide image (for SEO and accessibility)')
    title     = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Career Slider Item"
        verbose_name_plural = "Career Slider Items"

    def __str__(self):
        return self.title


class CareerWhyItem(models.Model):
    icon = models.CharField(
        max_length=80, blank=True,
        help_text="Font Awesome class e.g. 'fas fa-lightbulb'"
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Why Work With Us Item"
        verbose_name_plural = "Why Work With Us Items"

    def __str__(self):
        return self.title


class CareerJob(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    qualifications = RichTextField(help_text="Qualifications list — use bullet points in the editor")
    requirements = RichTextField(help_text="Job requirements — use bullet points in the editor")
    image     = models.ImageField(upload_to='careers/jobs/', blank=True, null=True)
    image_alt = models.CharField(max_length=200, blank=True, help_text='Alt text for the job image (for SEO and accessibility)')
    image_on_left = models.BooleanField(
        default=True,
        help_text="Checked = image on left side; unchecked = image on right side"
    )
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Career Job"
        verbose_name_plural = "Career Jobs"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)
            slug = base
            n = 1
            while CareerJob.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
