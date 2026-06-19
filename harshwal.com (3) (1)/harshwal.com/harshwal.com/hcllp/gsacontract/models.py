from django.db import models
from ckeditor_uploader.fields import RichTextUploadingField


class GSAHeroSettings(models.Model):
    MEDIA_TYPE_CHOICES = [('image', 'Image'), ('video', 'Video')]
    hero_title       = models.CharField(max_length=200, default="GSA PSS Contract")
    hero_media_type  = models.CharField(max_length=10, choices=MEDIA_TYPE_CHOICES, default='image')
    hero_image       = models.ImageField(upload_to='gsa/hero/', blank=True, null=True)
    hero_image_alt   = models.CharField(max_length=200, blank=True, help_text='Alt text for the hero background image (SEO & accessibility)')
    hero_video_url   = models.URLField(blank=True, help_text="YouTube embed URL e.g. https://www.youtube.com/embed/VIDEO_ID")
    hero_video_file  = models.FileField(upload_to='gsa/hero/videos/', blank=True, null=True)
    hero_video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the hero video (used as title= on the iframe/video element)')

    # ── SEO ──
    meta_title       = models.CharField(max_length=70, blank=True, help_text='SEO page title variable part (max 70 chars). Leave blank to use page default.')
    meta_description = models.TextField(blank=True, help_text='SEO meta description (max 170 chars). Leave blank to use page default.')

    class Meta:
        verbose_name_plural = "GSA Hero Settings"

    def __str__(self):
        return "GSA Hero Settings"


class GSAMainContent(models.Model):
    title   = models.CharField(max_length=300, default="Professional Services Schedule (PSS)")
    content = RichTextUploadingField(blank=True, help_text="Main description — supports lists, checkboxes, images, embedded videos")

    class Meta:
        verbose_name_plural = "GSA Main Content"

    def __str__(self):
        return "GSA Main Content"


class GSAContractPeriod(models.Model):
    period_text = models.CharField(
        max_length=300,
        default="Contract Period: July 3, 2023 through July 2, 2028"
    )

    class Meta:
        verbose_name_plural = "GSA Contract Period"

    def __str__(self):
        return self.period_text


class GSAPricingRow(models.Model):
    labor_category = models.CharField(max_length=200)
    sin_codes      = models.TextField(
        blank=True,
        help_text="One SIN code per line, e.g.:\n541611\n541612"
    )
    order          = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.labor_category


class GSAPricingColumn(models.Model):
    year_label = models.CharField(max_length=100, help_text="e.g., 07/03/23 to 07/02/24")
    order      = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.year_label


class GSAPricingCell(models.Model):
    row    = models.ForeignKey(GSAPricingRow, on_delete=models.CASCADE, related_name='cells')
    column = models.ForeignKey(GSAPricingColumn, on_delete=models.CASCADE, related_name='cells')
    price  = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        unique_together = ('row', 'column')

    def __str__(self):
        return f"{self.row} / {self.column}: ${self.price}"


class GSALaborDetailGroup(models.Model):
    title = models.CharField(max_length=200, help_text="e.g., Partner, Senior Manager")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title


class GSALaborDetailField(models.Model):
    group      = models.ForeignKey(GSALaborDetailGroup, on_delete=models.CASCADE, related_name='fields')
    field_name = models.CharField(max_length=200, help_text="e.g., Title, Functional Duties/Responsibilities")
    field_value = RichTextUploadingField(blank=True)
    order       = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.group.title} – {self.field_name}"
