from django.db import models
from django.utils.text import slugify
from ckeditor_uploader.fields import RichTextUploadingField


class Industry(models.Model):
    GROUP_GOVERNMENT = 'government'
    GROUP_TRIBAL = 'tribal'
    GROUP_WHO_WE_SERVE = 'who_we_serve'
    GROUP_SMALL_BUSINESS = 'small_business'
    GROUP_HEALTHCARE = 'healthcare'
    GROUP_GAMING = 'gaming'

    GROUP_CHOICES = [
        (GROUP_GOVERNMENT, 'Government'),
        (GROUP_TRIBAL, 'Tribal'),
        (GROUP_WHO_WE_SERVE, 'Who We Serve'),
        (GROUP_SMALL_BUSINESS, 'Small Business'),
        (GROUP_HEALTHCARE, 'Healthcare'),
        (GROUP_GAMING, 'Gaming & Hospitality'),
    ]

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    group = models.CharField(max_length=20, choices=GROUP_CHOICES, default=GROUP_GOVERNMENT)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    # Hero section
    hero_image     = models.ImageField(upload_to='industries/hero/', blank=True, null=True)
    hero_image_alt = models.CharField(max_length=200, blank=True, help_text='Alt text for the hero image (for SEO and accessibility)')
    hero_tag = models.CharField(max_length=100, blank=True, default='Industry Solutions')
    hero_title = models.CharField(max_length=200)
    hero_subtitle = models.TextField(blank=True)

    # CTA section
    cta_title = models.CharField(max_length=200, default='Ready to Work With Us?')
    cta_text = models.TextField(blank=True, default='Let our experts provide tailored solutions for your industry.')
    cta_button_text = models.CharField(max_length=100, default='Contact Us')
    cta_button_link = models.CharField(max_length=200, default='/contact/')

    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use hero_title.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero_subtitle.")

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Industry'
        verbose_name_plural = 'Industries'

    def save(self, *args, **kwargs):
        base_slug = slugify(self.slug or self.name) or 'industry'
        candidate = base_slug
        suffix = 2

        while Industry.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
            candidate = f'{base_slug}-{suffix}'
            suffix += 1

        self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('industries:industry_detail', kwargs={'slug': self.slug})


class IndustryBlock(models.Model):
    """Alternating image + text content block for industry pages."""
    industry  = models.ForeignKey(Industry, on_delete=models.CASCADE, related_name='blocks')
    title     = models.CharField(max_length=200)
    description = models.TextField()
    image     = models.ImageField(upload_to='industries/blocks/')
    image_alt = models.CharField(max_length=200, blank=True, help_text='Alt text for the block image (for SEO and accessibility)')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f'{self.industry.name} — {self.title}'


class IndustryNewsItem(models.Model):
    """Masonry-style gallery/insights card for industry pages."""
    CARD_NORMAL = 'normal'
    CARD_LARGE = 'large'
    CARD_TALL = 'tall'

    CARD_SIZES = [
        (CARD_NORMAL, 'Normal (1×1)'),
        (CARD_LARGE, 'Large (2×2) — Feature card'),
        (CARD_TALL, 'Tall (1×2)'),
    ]

    industry  = models.ForeignKey(Industry, on_delete=models.CASCADE, related_name='news_items')
    image     = models.ImageField(upload_to='industries/news/')
    image_alt = models.CharField(max_length=200, blank=True, help_text='Alt text for the card image (for SEO and accessibility)')
    title     = models.CharField(max_length=200)
    size = models.CharField(max_length=10, choices=CARD_SIZES, default=CARD_NORMAL)
    link = models.URLField(blank=True, help_text='Optional URL when card is clicked')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f'{self.industry.name} — {self.title}'


class IndustryProduct(models.Model):
    MEDIA_IMAGE = 'image'
    MEDIA_VIDEO = 'video'
    MEDIA_CHOICES = [
        (MEDIA_IMAGE, 'Image'),
        (MEDIA_VIDEO, 'Video (URL)'),
    ]

    industry   = models.ForeignKey(Industry, on_delete=models.CASCADE, related_name='products')
    media_type = models.CharField(max_length=10, choices=MEDIA_CHOICES, default=MEDIA_IMAGE)
    image      = models.ImageField(upload_to='industries/products/', blank=True, null=True)
    image_alt  = models.CharField(max_length=200, blank=True, help_text='Alt text for the product image (for SEO and accessibility)')
    video_url  = models.URLField(blank=True, help_text='YouTube / Vimeo embed URL')
    title = models.CharField(max_length=200)
    description = RichTextUploadingField(config_name='news_body', blank=True, help_text='Product / service description')
    button_text = models.CharField(max_length=100, blank=True, default='Learn More')
    button_link = models.CharField(max_length=500, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = 'Industry Product'
        verbose_name_plural = 'Industry Products'

    def __str__(self):
        return f'{self.industry.name} — {self.title}'


class IndustryFAQ(models.Model):
    industry = models.ForeignKey(Industry, on_delete=models.CASCADE, related_name='faqs')
    question = models.CharField(max_length=300)
    answer = RichTextUploadingField(config_name='news_body', help_text='Answer text (HTML supported)')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = 'Industry FAQ'
        verbose_name_plural = 'Industry FAQs'

    def __str__(self):
        return f'{self.industry.name} — {self.question[:60]}'
