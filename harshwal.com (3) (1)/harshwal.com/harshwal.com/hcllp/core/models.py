from django.db import models
from datetime import datetime
from ckeditor.fields import RichTextField
from ckeditor_uploader.fields import RichTextUploadingField
from django.utils.text import slugify


class VisitorSession(models.Model):
    """One row per Django session — stitches all page visits and any form submission together."""
    session_key  = models.CharField(max_length=100, unique=True, db_index=True)
    ip_address   = models.GenericIPAddressField(null=True, blank=True)
    country      = models.CharField(max_length=100, blank=True)
    city         = models.CharField(max_length=100, blank=True)
    device_type  = models.CharField(max_length=20, blank=True)
    browser      = models.CharField(max_length=100, blank=True)
    os           = models.CharField(max_length=100, blank=True)
    referrer     = models.CharField(max_length=500, blank=True)   # first referrer only
    first_seen   = models.DateTimeField(auto_now_add=True)
    last_seen    = models.DateTimeField(auto_now=True)
    page_count   = models.PositiveIntegerField(default=0)
    is_returning = models.BooleanField(default=False)
    # Set when the visitor submits the contact form
    contact      = models.ForeignKey(
        'contact.ContactSubmission',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='sessions',
    )

    class Meta:
        ordering = ['-last_seen']
        verbose_name = 'Visitor Session'
        verbose_name_plural = 'Visitor Sessions'

    def __str__(self):
        label = self.contact.full_name if self.contact_id else 'Anonymous'
        return f"{label} — {self.ip_address} — {self.first_seen:%Y-%m-%d %H:%M}"

    @property
    def converted(self):
        return self.contact_id is not None


class VisitorLog(models.Model):
    ip_address   = models.GenericIPAddressField(null=True, blank=True)
    user_agent   = models.TextField(blank=True)
    os           = models.CharField(max_length=100, blank=True)
    browser      = models.CharField(max_length=100, blank=True)
    device_type  = models.CharField(max_length=20, blank=True)  # mobile/tablet/pc
    path         = models.CharField(max_length=500)
    referrer     = models.CharField(max_length=500, blank=True)
    session_key  = models.CharField(max_length=100, blank=True)
    session      = models.ForeignKey(
        VisitorSession,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='page_visits',
    )
    method       = models.CharField(max_length=10, default='GET')
    timestamp    = models.DateTimeField(auto_now_add=True)
    # Level 3 — Geographic
    country      = models.CharField(max_length=100, blank=True)
    city         = models.CharField(max_length=100, blank=True)
    full_location = models.CharField(max_length=200, blank=True)
    # Level 6 — Returning visitor
    is_returning = models.BooleanField(default=False)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Visitor Log'
        verbose_name_plural = 'Visitor Logs'

    def __str__(self):
        return f"{self.ip_address} — {self.path} — {self.timestamp:%Y-%m-%d %H:%M}"


class ClickLog(models.Model):
    ip_address  = models.GenericIPAddressField(null=True, blank=True)
    session_key = models.CharField(max_length=100, blank=True)
    path        = models.CharField(max_length=500, blank=True)
    element     = models.CharField(max_length=20, blank=True)   # A / BUTTON
    text        = models.CharField(max_length=200, blank=True)
    href        = models.CharField(max_length=500, blank=True)
    timestamp   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Click Log'
        verbose_name_plural = 'Click Logs'

    def __str__(self):
        return f"{self.ip_address} clicked {self.text[:40]} on {self.path}"

# ==========================================
# SITE SETTINGS (Footer Year)
# ==========================================
def _current_year():
    return str(datetime.now().year)


class SiteSetting(models.Model):
    footer_year = models.CharField(
        max_length=10,
        default=_current_year,
        help_text="Year shown in footer copyright (e.g., '2026')"
    )
    
    class Meta:
        verbose_name = "Site Setting"
        verbose_name_plural = "Site Settings"
    
    def __str__(self):
        return "Site Settings"


# ==========================================
# STATS / COUNTERS
# ==========================================
class Stat(models.Model):
    number = models.CharField(
        max_length=20, 
        help_text="The number with suffix (e.g., '400+', '15+', '4')"
    )
    label = models.CharField(
        max_length=100, 
        help_text="Label below number (e.g., 'Clients Served')"
    )
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Stat"
        verbose_name_plural = "Stats"
    
    def __str__(self):
        return f"{self.number} {self.label}"


# ==========================================
# ABOUT SECTION (Homepage)
# ==========================================
class AboutSection(models.Model):
    subtitle = models.CharField(
        max_length=100, 
        default="About Our Company",
        help_text="Small text above title"
    )
    title = models.CharField(
        max_length=200, 
        default="Trusted Financial Partners for Over 15 Years",
        help_text="Main heading"
    )
    # description = models.TextField(
    #     help_text="Main paragraph text (can have multiple paragraphs separated by blank lines)"
    # )
    description = RichTextField(  # Changed from models.TextField
        help_text="Main paragraph text. You can add links by selecting text and clicking the link button."
    )
    
    # Features (checkmark items)
    feature1_title = models.CharField(max_length=100, default="Expert Team")
    feature1_text = models.CharField(max_length=200, default="Certified professionals with specialized expertise")
    
    feature2_title = models.CharField(max_length=100, default="Client Focused")
    feature2_text = models.CharField(max_length=200, default="Tailored solutions for your specific needs")
    
    # Button
    button_text = models.CharField(max_length=50, default="Learn More About Us")
    button_link = models.CharField(max_length=200, default="/about/")
    
    # Image
    image = models.ImageField(
        upload_to='about/',
        help_text="Office/building image. Recommended: 800x600px"
    )
    image_alt = models.CharField(
        max_length=200, blank=True,
        help_text="Alt text for the office image (for SEO and accessibility)"
    )

    # Badge on image
    badge_number = models.CharField(max_length=10, default="15+")
    badge_text = models.CharField(max_length=50, default="Years of Excellence")

    class Meta:
        verbose_name = "About Section"
        verbose_name_plural = "About Section"
    
    def __str__(self):
        return "Homepage About Section"


# ==========================================
# SERVICES SECTION HEADER
# ==========================================
class ServiceSection(models.Model):
    subtitle = models.CharField(
        max_length=100, 
        default="What We Do",
        help_text="Small text above title"
    )
    title = models.CharField(
        max_length=100, 
        default="Our Services",
        help_text="Main section title"
    )
    
    class Meta:
        verbose_name = "Services Section Header"
        verbose_name_plural = "Services Section Header"
    
    def __str__(self):
        return "Services Section Header"


# ==========================================
# SERVICES
# ==========================================
class Service(models.Model):
    ICON_CHOICES = [
        ('fas fa-clipboard-check', 'Clipboard Check (Audit)'),
        ('fas fa-calculator', 'Calculator (Accounting)'),
        ('fas fa-dollar-sign', 'Dollar Sign (Tax)'),
        ('fas fa-shield-alt', 'Shield (IT Security)'),
        ('fas fa-users-cog', 'Users Cog (Virtual Services)'),
        ('fas fa-cogs', 'Cogs (Consulting)'),
        ('fas fa-search-dollar', 'Search Dollar'),
        ('fas fa-file-invoice-dollar', 'File Invoice'),
        ('fas fa-laptop-code', 'Laptop Code'),
        ('fas fa-handshake', 'Handshake'),
        ('fas fa-chart-line', 'Chart Line'),
        ('fas fa-balance-scale', 'Balance Scale'),
    ]
    
    icon = models.CharField(
        max_length=50, 
        choices=ICON_CHOICES, 
        default='fas fa-clipboard-check',
        help_text="Icon for this service"
    )
    title = models.CharField(max_length=100)
    description = models.TextField()
    link = models.CharField(
        max_length=200, 
        default="#", 
        help_text="URL for 'Read More' link"
    )
    
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Service"
        verbose_name_plural = "Services"
    
    def __str__(self):
        return self.title


# ==========================================
# UNIFIED SERVICE PAGES (Dynamic)
# ==========================================
class ServicePage(models.Model):
    HERO_OPTION_CHOICES = [
        ("trust", "TRUST. INTEGRITY. RESULTS."),
        ("mission", "GOVERNMENT. SERVED RIGHT."),
        ("partnership", "YOUR GOVERNMENT FINANCE PARTNER."),
    ]

    # Basic Info
    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    icon = models.CharField(
        max_length=100,
        blank=True,
        help_text="FontAwesome icon e.g., 'fas fa-shield-alt'",
    )
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    # Hero Section
    hero_option = models.CharField(max_length=20, choices=HERO_OPTION_CHOICES, default="trust")
    hero_tagline = models.CharField(max_length=200, blank=True, help_text="Small tagline above title")
    hero_title = models.CharField(max_length=300, blank=True)
    hero_subtitle = models.TextField(blank=True)
    hero_button_text = models.CharField(max_length=100, default="Get Started")
    hero_button_link = models.CharField(max_length=200, default="/contact/")
    hero_background_image = models.ImageField(upload_to="services/hero/", blank=True, null=True)

    # Main Content
    content_block_1 = RichTextField(blank=True, help_text="Main introduction content")
    content_block_2 = RichTextField(blank=True, help_text="Secondary content section")
    content_block_3 = RichTextField(blank=True, help_text="Additional content")

    # Dynamic Lists
    features_title = models.CharField(max_length=200, default="Key Features", blank=True)
    features = models.JSONField(default=list, blank=True, help_text='["Feature 1", "Feature 2", "Feature 3"]')

    benefits_title = models.CharField(max_length=200, default="Benefits", blank=True)
    benefits = models.JSONField(default=list, blank=True, help_text='["Benefit 1", "Benefit 2"]')

    process_title = models.CharField(max_length=200, default="How It Works", blank=True)
    process_steps = models.JSONField(
        default=list, blank=True, help_text='[{"title": "Step 1", "description": "..."}]'
    )

    why_choose_title = models.CharField(max_length=200, default="Why Choose Us", blank=True)
    why_choose_points = models.JSONField(default=list, blank=True, help_text='["Point 1", "Point 2"]')

    # FAQ Section
    faq_title = models.CharField(max_length=200, default="FAQs", blank=True)
    faqs = models.JSONField(
        default=list, blank=True, help_text='[{"question": "Q1", "answer": "A1"}]'
    )

    # CTA Section
    cta_title = models.CharField(max_length=200, blank=True)
    cta_description = models.TextField(blank=True)
    cta_button_text = models.CharField(max_length=100, default="Contact Us")
    cta_button_link = models.CharField(max_length=200, default="/contact/")

    # SEO
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Service Page"
        verbose_name_plural = "Service Pages"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# ==========================================
# HERO SLIDES (Homepage Carousel)
# ==========================================
class HeroSlide(models.Model):
    """Homepage hero carousel slides (admin-manageable)."""

    SLIDE_TYPE_CHOICES = [
        ("image", "Image Background"),
        ("video", "Video Background"),
        ("gradient", "Gradient Background"),
    ]

    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    description = models.TextField(blank=True)

    button_text = models.CharField(max_length=100, default="Learn More")
    button_link = models.CharField(max_length=200, default="#")
    button2_text = models.CharField(max_length=100, blank=True)
    button2_link = models.CharField(max_length=200, blank=True)

    slide_type = models.CharField(max_length=20, choices=SLIDE_TYPE_CHOICES, default="image")
    image      = models.ImageField(upload_to="hero_slides/", blank=True, null=True)

    # ── Video options ──────────────────────────────────────────────────────────
    video_file = models.FileField(
        upload_to="hero_videos/",
        blank=True, null=True,
        help_text="Upload an MP4 video file — used as full-screen background video (recommended over embed URL)",
    )
    video_url = models.URLField(
        blank=True,
        help_text="YouTube/Vimeo embed URL — only used when no video file is uploaded. "
                  "Example: https://www.youtube.com/embed/VIDEO_ID",
    )

    gradient_start = models.CharField(max_length=20, default="#667eea")
    gradient_end   = models.CharField(max_length=20, default="#764ba2")

    order     = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    image_alt = models.CharField(max_length=200, blank=True, help_text='Alt text for the slide image (for accessibility and SEO)')

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Hero Slide"
        verbose_name_plural = "Hero Slides"

    def __str__(self) -> str:
        return self.title

    @property
    def embed_url_autoplay(self) -> str:
        """Return video_url with autoplay/mute parameters appended automatically."""
        url = (self.video_url or "").strip()
        if not url:
            return ""
        sep = "&" if "?" in url else "?"
        if "youtube.com/embed/" in url or "youtu.be/" in url:
            # Extract video id for loop playlist parameter
            vid_id = url.split("/embed/")[-1].split("?")[0] if "/embed/" in url else url.split("/")[-1].split("?")[0]
            return f"{url}{sep}autoplay=1&mute=1&loop=1&playlist={vid_id}&controls=0&rel=0&playsinline=1"
        if "vimeo.com" in url:
            return f"{url}{sep}autoplay=1&muted=1&loop=1&background=1"
        # Generic fallback — just return as-is
        return url


# ==========================================
# GENERIC SERVICE PAGES (Legacy-Template CMS)
# ==========================================
class GenericServicePage(models.Model):
    """Generic data model used by multiple legacy service templates."""

    CATEGORY_CHOICES = [
        ("audit", "Audit Services"),
        ("accounting", "Accounting Services"),
        ("tax", "Tax Services"),
        ("outsourcing", "Outsourcing & Virtual"),
        ("cybersecurity", "Cybersecurity"),
        ("it", "Information Technology"),
        ("consulting", "Consulting Services"),
    ]

    service_name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="audit")
    icon = models.CharField(
        max_length=100,
        blank=True,
        help_text="FontAwesome icon class (e.g., 'fas fa-shield-alt')",
    )
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    # Hero
    hero_title = models.CharField(max_length=300, blank=True)
    hero_subtitle = models.TextField(blank=True)
    hero_tagline = models.CharField(max_length=200, blank=True)
    hero_button_text = models.CharField(max_length=100, default="Learn More")
    hero_button_link = models.CharField(max_length=200, default="/contact/")
    hero_image = models.ImageField(upload_to="services/generic/", blank=True, null=True)

    # Content
    main_content = RichTextField(blank=True, help_text="Main description/content")
    why_choose_content = RichTextField(blank=True, help_text="Why choose us section")
    process_content = RichTextField(blank=True, help_text="Process/steps section")

    # Lists
    features = models.JSONField(default=list, blank=True, help_text='["Feature 1", "Feature 2"]')
    benefits = models.JSONField(default=list, blank=True, help_text='["Benefit 1", "Benefit 2"]')
    faqs = models.JSONField(default=list, blank=True, help_text='[{"question":"Q","answer":"A"}]')

    # CTA
    cta_title = models.CharField(max_length=200, blank=True)
    cta_description = models.TextField(blank=True)
    cta_button_text = models.CharField(max_length=100, default="Contact Us")
    cta_button_link = models.CharField(max_length=200, default="/contact/")

    # SEO
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category", "order", "service_name"]
        verbose_name = "Generic Service Page"
        verbose_name_plural = "Generic Service Pages"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.service_name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.get_category_display()} - {self.service_name}"


class BaseAdditionalServicePage(models.Model):
    HERO_OPTION_CHOICES = [
        ("trust", "TRUST. INTEGRITY. RESULTS."),
        ("mission", "GOVERNMENT. SERVED RIGHT."),
        ("partnership", "YOUR GOVERNMENT FINANCE PARTNER."),
    ]

    service_name = models.CharField(max_length=200)
    slug = models.SlugField(blank=True)
    category = models.CharField(max_length=50, choices=GenericServicePage.CATEGORY_CHOICES, default="audit")
    icon = models.CharField(
        max_length=100,
        blank=True,
        help_text="FontAwesome icon class (e.g., 'fas fa-shield-alt')",
    )
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    # Theme (per-service unique look while keeping same overall flow)
    theme_accent_1 = models.CharField(max_length=20, blank=True, help_text="Hex color like #667eea")
    theme_accent_2 = models.CharField(max_length=20, blank=True, help_text="Hex color like #764ba2")
    theme_tilt_intensity = models.IntegerField(default=6, help_text="3D hover intensity (0-12)")

    hero_title = models.CharField(max_length=300, blank=True)
    hero_subtitle = models.TextField(blank=True)
    hero_tagline = models.CharField(max_length=200, blank=True)
    hero_option = models.CharField(max_length=20, choices=HERO_OPTION_CHOICES, default="trust")
    hero_button_text = models.CharField(max_length=100, default="Learn More")
    hero_button_link = models.CharField(max_length=200, default="/contact/")
    hero_image = models.ImageField(upload_to="services/generic/", blank=True, null=True)

    # ServicePage-style hero background alias (preferred by the main service template)
    hero_background_image = models.ImageField(upload_to="services/hero/", blank=True, null=True)

    # ServicePage-style content flow (preferred)
    content_block_1 = RichTextField(blank=True, help_text="Main introduction content")
    content_block_2 = RichTextField(blank=True, help_text="Secondary content section")
    content_block_3 = RichTextField(blank=True, help_text="Additional content")

    features_title = models.CharField(max_length=200, default="Key Features", blank=True)
    benefits_title = models.CharField(max_length=200, default="Benefits", blank=True)
    process_title = models.CharField(max_length=200, default="How It Works", blank=True)
    why_choose_title = models.CharField(max_length=200, default="Why Choose Us", blank=True)
    faq_title = models.CharField(max_length=200, default="FAQs", blank=True)

    process_steps = models.JSONField(
        default=list, blank=True, help_text='[{"title": "Step 1", "description": "..."}]'
    )
    why_choose_points = models.JSONField(default=list, blank=True, help_text='["Point 1", "Point 2"]')

    # Legacy fields kept for backward compatibility (used by older generic-service template)
    main_content = RichTextField(blank=True, help_text="Main description/content")
    why_choose_content = RichTextField(blank=True, help_text="Why choose us section")
    process_content = RichTextField(blank=True, help_text="Process/steps section")

    features = models.JSONField(default=list, blank=True, help_text='["Feature 1", "Feature 2"]')
    benefits = models.JSONField(default=list, blank=True, help_text='["Benefit 1", "Benefit 2"]')
    faqs = models.JSONField(default=list, blank=True, help_text='[{"question":"Q","answer":"A"}]')

    cta_title = models.CharField(max_length=200, blank=True)
    cta_description = models.TextField(blank=True)
    cta_button_text = models.CharField(max_length=100, default="Contact Us")
    cta_button_link = models.CharField(max_length=200, default="/contact/")

    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["order", "service_name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.service_name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.service_name


class AccountingPoliciesPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Accounting Policies"
        verbose_name_plural = "Accounting Policies"


class AccountingSoftwareImplementationPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Accounting Software Implementation"
        verbose_name_plural = "Accounting Software Implementation"


class AccountsPayableReceivablePage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Accounts Payable & Receivable"
        verbose_name_plural = "Accounts Payable & Receivable"


class AuditPreparationPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Audit Preparation"
        verbose_name_plural = "Audit Preparation"


class BusinessPersonalTaxPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Business & Personal Tax"
        verbose_name_plural = "Business & Personal Tax"


class CasinoAuditPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Casino Audit"
        verbose_name_plural = "Casino Audit"


class CloudSecurityPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Cloud Security"
        verbose_name_plural = "Cloud Security"


class DisasterRecoveryPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Disaster Recovery"
        verbose_name_plural = "Disaster Recovery"


class EncryptionPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Encryption"
        verbose_name_plural = "Encryption"


class FinancialAccountingPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Financial Accounting"
        verbose_name_plural = "Financial Accounting"


class FTRServicePage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "FTR Service"
        verbose_name_plural = "FTR Service"


class GeneralLedgerReconstructionPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "General Ledger Reconstruction"
        verbose_name_plural = "General Ledger Reconstruction"


class GovernmentAuditPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Government Audit"
        verbose_name_plural = "Government Audit"


class HRConsultingPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "HR Consulting"
        verbose_name_plural = "HR Consulting"


class IncomeTaxPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Income Tax"
        verbose_name_plural = "Income Tax"


class InformationSystemAuditPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Information System Audit"
        verbose_name_plural = "Information System Audit"


class InternalAuditPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Internal Audit"
        verbose_name_plural = "Internal Audit"


class InternationalTaxPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "International Tax"
        verbose_name_plural = "International Tax"


class NetworkDefenseAuditPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Network Defense Audit"
        verbose_name_plural = "Network Defense Audit"


class NotForProfitTax990Page(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Not-for-Profit Tax (990)"
        verbose_name_plural = "Not-for-Profit Tax (990)"


class OutsourcedAccountingPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Outsourced Accounting"
        verbose_name_plural = "Outsourced Accounting"


class OutsourcedAuditSupportPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Outsourced Audit Support"
        verbose_name_plural = "Outsourced Audit Support"


class OutsourcedBookkeepingPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Outsourced Bookkeeping"
        verbose_name_plural = "Outsourced Bookkeeping"


class OutsourcedTaxPreparationPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Outsourced Tax Preparation"
        verbose_name_plural = "Outsourced Tax Preparation"


class PayrollServicesPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Payroll Services"
        verbose_name_plural = "Payroll Services"


class PenetrationTestingPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Penetration Testing"
        verbose_name_plural = "Penetration Testing"


class StateLocalTaxPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "State & Local Tax"
        verbose_name_plural = "State & Local Tax"


class TaxAccountingReportingStrategiesPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Tax Accounting Reporting Strategies"
        verbose_name_plural = "Tax Accounting Reporting Strategies"


class TaxPlanningPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Tax Planning"
        verbose_name_plural = "Tax Planning"


class UserEducationPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "User Education"
        verbose_name_plural = "User Education"


class WebVulnerabilitiesPage(BaseAdditionalServicePage):
    class Meta(BaseAdditionalServicePage.Meta):
        verbose_name = "Web Vulnerabilities"
        verbose_name_plural = "Web Vulnerabilities"


# ==========================================
# WHY CHOOSE US SECTION (Homepage)
# ==========================================
class WhyChooseSection(models.Model):
    subtitle = models.CharField(
        max_length=100,
        help_text="Small text above title (e.g., 'Why Choose Us?')"
    )
    title = models.CharField(
        max_length=200,
        help_text="Main heading (e.g., 'Why Harshwal & Company LLP?')"
    )
    description = models.TextField(
        help_text="Description text below title"
    )
    
    # Image
    image = models.ImageField(
        upload_to='why_choose/',
        help_text="Team/office image. Recommended: 800x600px"
    )
    image_alt = models.CharField(
        max_length=200, blank=True,
        help_text="Alt text for the image (for SEO and accessibility)"
    )

    # Point 1
    point1_title = models.CharField(max_length=100)
    point1_text = models.CharField(max_length=300)
    
    # Point 2
    point2_title = models.CharField(max_length=100)
    point2_text = models.CharField(max_length=300)
    
    # Point 3
    point3_title = models.CharField(max_length=100)
    point3_text = models.CharField(max_length=300)
    
    # Point 4
    point4_title = models.CharField(max_length=100)
    point4_text = models.CharField(max_length=300)
    
    # Button
    button_text = models.CharField(max_length=50)
    button_link = models.CharField(max_length=200)
    
    class Meta:
        verbose_name = "Why Choose Us Section"
        verbose_name_plural = "Why Choose Us Section"
    
    def __str__(self):
        return "Homepage Why Choose Us Section"


# ==========================================
# RFP SUBMISSIONS
# ==========================================
class RFPSubmission(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'),
        ('reviewed', 'Reviewed'),
        ('contacted', 'Contacted'),
        ('closed', 'Closed'),
    ]
    
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    job_title = models.CharField(max_length=100)
    company = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField()
    
    attachment = models.FileField(
        upload_to='rfp_attachments/',
        blank=True,
        null=True
    )
    comments = models.TextField(blank=True, null=True)
    agreed_to_terms = models.BooleanField(default=False)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    admin_notes = models.TextField(blank=True, null=True)
    
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-submitted_at']
        verbose_name = "RFP Submission"
        verbose_name_plural = "RFP Submissions"
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.company}"


# ==========================================
# FINANCIAL AUDIT PAGE - PARENT MODEL
# ==========================================
class FinancialAuditPage(models.Model):
    """
    Parent model for Financial Audit Page.
    All sections are linked to this model.
    Only one instance should exist.
    """
    page_name = models.CharField(
        max_length=100,
        help_text="Internal name for this page"
    )
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Hero Section
    hero_subtitle = models.CharField(
        max_length=100,
        help_text="Small text above main title"
    )
    hero_title = models.CharField(
        max_length=200,
        help_text="Main hero title (use <br> for line break)"
    )
    hero_tagline = models.CharField(
        max_length=150,
        help_text="Short tagline below title"
    )
    hero_description = models.TextField(
        help_text="Hero description text"
    )
    hero_image = models.ImageField(
        upload_to='financial_audit/',
        help_text="Hero background image. Recommended: 1920x1080px"
    )
    hero_button_text = models.CharField(
        max_length=50,
        help_text="Primary button text"
    )
    hero_button_link = models.CharField(
        max_length=200,
        help_text="Primary button link"
    )
    
    # Overview Section
    overview_subtitle = models.CharField(
        max_length=100,
        help_text="Small text above title"
    )
    overview_title = models.CharField(
        max_length=200,
        help_text="Section title"
    )
    overview_paragraph1 = models.TextField(
        help_text="First paragraph"
    )
    overview_paragraph2 = models.TextField(
        help_text="Second paragraph"
    )
    overview_image = models.ImageField(
        upload_to='financial_audit/',
        help_text="Overview section image. Recommended: 800x600px"
    )
    
    # Services Section Header
    services_subtitle = models.CharField(
        max_length=100,
        help_text="Small text above title"
    )
    services_title = models.CharField(
        max_length=200,
        help_text="Section title"
    )
    services_tagline = models.TextField(
        help_text="Tagline/note at the bottom of the services grid"
    )
    
    # Why Choose Us Section Header
    why_choose_subtitle = models.CharField(
        max_length=100,
        help_text="Small text above title"
    )
    why_choose_title = models.CharField(
        max_length=200,
        help_text="Section title"
    )
    why_choose_tagline = models.TextField(
        help_text="Tagline at the bottom of the section"
    )
    why_choose_image = models.ImageField(
        upload_to='financial_audit/',
        help_text="Section image. Recommended: 800x600px"
    )
    
    # Process Section Header
    process_subtitle = models.CharField(
        max_length=100,
        help_text="Small text above title"
    )
    process_title = models.CharField(
        max_length=200,
        help_text="Section title"
    )
    process_tagline = models.TextField(
        help_text="Tagline/note at the bottom of the section"
    )
    
    # Value Section Header
    value_subtitle = models.CharField(
        max_length=100,
        help_text="Small text above title"
    )
    value_title = models.CharField(
        max_length=200,
        help_text="Section title"
    )
    value_intro_text = models.CharField(
        max_length=200,
        help_text="Intro text before the list"
    )
    value_image = models.ImageField(
        upload_to='financial_audit/',
        help_text="Section image. Recommended: 800x600px"
    )
    
    # FAQ Section Header
    faq_subtitle = models.CharField(
        max_length=100,
        help_text="Small text above title"
    )
    faq_title = models.CharField(
        max_length=200,
        help_text="Section title"
    )
    
    # CTA Section
    cta_title = models.CharField(
        max_length=200,
        help_text="CTA title"
    )
    cta_description = models.TextField(
        help_text="CTA description"
    )
    cta_button1_text = models.CharField(
        max_length=50,
        help_text="Primary button text"
    )
    cta_button1_link = models.CharField(
        max_length=200,
        help_text="Primary button link"
    )
    cta_button2_text = models.CharField(
        max_length=50,
        help_text="Secondary button text"
    )
    cta_button2_link = models.CharField(
        max_length=200,
        help_text="Secondary button link"
    )
    

    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Financial Audit Page"
        verbose_name_plural = "Financial Audit Page"
    
    def __str__(self):
        return self.page_name


# ==========================================
# FINANCIAL AUDIT - SERVICE CARDS
# ==========================================
class FinancialAuditServiceCard(models.Model):
    """Individual service cards for Financial Audit page"""
    ICON_CHOICES = [
        ('fas fa-search-dollar', 'Search Dollar'),
        ('fas fa-file-invoice', 'File Invoice'),
        ('fas fa-shield-alt', 'Shield'),
        ('fas fa-check-double', 'Check Double'),
        ('fas fa-exclamation-triangle', 'Exclamation Triangle'),
        ('fas fa-file-alt', 'File Alt'),
        ('fas fa-clipboard-check', 'Clipboard Check'),
        ('fas fa-calculator', 'Calculator'),
        ('fas fa-balance-scale', 'Balance Scale'),
        ('fas fa-chart-line', 'Chart Line'),
        ('fas fa-cogs', 'Cogs'),
        ('fas fa-handshake', 'Handshake'),
    ]
    
    page = models.ForeignKey(
        FinancialAuditPage,
        on_delete=models.CASCADE,
        related_name='service_cards'
    )
    icon = models.CharField(
        max_length=50,
        choices=ICON_CHOICES,
        default='fas fa-search-dollar',
        help_text="Icon for this service card"
    )
    title = models.CharField(
        max_length=100,
        help_text="Service card title"
    )
    description = models.TextField(
        help_text="Service card description"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower numbers appear first)"
    )
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Service Card"
        verbose_name_plural = "Service Cards"
    
    def __str__(self):
        return self.title


# ==========================================
# FINANCIAL AUDIT - WHY CHOOSE POINTS
# ==========================================
class FinancialAuditWhyChoosePoint(models.Model):
    """Individual points for Why Choose Us section"""
    ICON_CHOICES = [
        ('fas fa-flag-usa', 'US Flag'),
        ('fas fa-balance-scale', 'Balance Scale'),
        ('fas fa-crosshairs', 'Crosshairs'),
        ('fas fa-comments', 'Comments'),
        ('fas fa-clock', 'Clock'),
        ('fas fa-shield-alt', 'Shield'),
        ('fas fa-check-circle', 'Check Circle'),
        ('fas fa-award', 'Award'),
        ('fas fa-users', 'Users'),
        ('fas fa-handshake', 'Handshake'),
    ]
    
    page = models.ForeignKey(
        FinancialAuditPage,
        on_delete=models.CASCADE,
        related_name='why_choose_points'
    )
    icon = models.CharField(
        max_length=50,
        choices=ICON_CHOICES,
        default='fas fa-check-circle',
        help_text="Icon for this point"
    )
    title = models.CharField(
        max_length=100,
        help_text="Point title"
    )
    description = models.CharField(
        max_length=300,
        help_text="Point description"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower numbers appear first)"
    )
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Why Choose Point"
        verbose_name_plural = "Why Choose Points"
    
    def __str__(self):
        return self.title


# ==========================================
# FINANCIAL AUDIT - PROCESS STEPS
# ==========================================
class FinancialAuditProcessStep(models.Model):
    """Individual process steps for Financial Audit page"""
    page = models.ForeignKey(
        FinancialAuditPage,
        on_delete=models.CASCADE,
        related_name='process_steps'
    )
    step_number = models.PositiveIntegerField(
        default=1,
        help_text="Step number (1, 2, 3, etc.)"
    )
    title = models.CharField(
        max_length=100,
        help_text="Step title"
    )
    description = models.TextField(
        help_text="Step description"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower numbers appear first)"
    )
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Process Step"
        verbose_name_plural = "Process Steps"
    
    def __str__(self):
        return f"Step {self.step_number}: {self.title}"


# ==========================================
# FINANCIAL AUDIT - VALUE POINTS
# ==========================================
class FinancialAuditValuePoint(models.Model):
    """Individual value points for Financial Audit page"""
    page = models.ForeignKey(
        FinancialAuditPage,
        on_delete=models.CASCADE,
        related_name='value_points'
    )
    text = models.CharField(
        max_length=200,
        help_text="Value point text"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower numbers appear first)"
    )
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Value Point"
        verbose_name_plural = "Value Points"
    
    def __str__(self):
        return self.text


# ==========================================
# FINANCIAL AUDIT - FAQ ITEMS
# ==========================================
class FinancialAuditFAQ(models.Model):
    """Individual FAQ items for Financial Audit page"""
    page = models.ForeignKey(
        FinancialAuditPage,
        on_delete=models.CASCADE,
        related_name='faqs'
    )
    question = models.CharField(
        max_length=300,
        help_text="FAQ question"
    )
    answer = models.TextField(
        help_text="FAQ answer"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower numbers appear first)"
    )
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"
    
    def __str__(self):
        return self.question

class EmployeeBenefitPlanAuditPage(models.Model):
    """Main page content for Employee Benefit Plan Audit"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Employee Benefit Plan Audit')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True)
    hero_title = models.CharField(max_length=255, blank=True)
    hero_subtitle = models.TextField(blank=True)
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── ABOUT SECTION ──
    about_label = models.CharField(max_length=255, blank=True)
    about_title = models.CharField(max_length=255, blank=True)
    about_description = models.TextField(blank=True)
    about_image = models.ImageField(upload_to='services/employee-benefit-plan-audit/', blank=True, null=True)

    # ── PLAN TYPES SECTION ──
    plan_types_heading = models.CharField(max_length=500, blank=True)

    # ── AICPA SECTION ──
    aicpa_title = models.CharField(max_length=500, blank=True)
    aicpa_paragraph1 = models.TextField(blank=True, help_text="First paragraph")
    aicpa_paragraph2 = models.TextField(blank=True, help_text="Second paragraph")
    aicpa_paragraph3 = models.TextField(blank=True, help_text="Third paragraph")
    aicpa_image = models.ImageField(upload_to='services/employee-benefit-plan-audit/', blank=True, null=True)

    # ── SOLUTIONS SECTION ──
    solutions_title = models.CharField(max_length=255, blank=True)
    solutions_tagline = models.TextField(blank=True)

    # ── WHY CHOOSE SECTION ──
    why_choose_title = models.CharField(max_length=255, blank=True)
    why_choose_paragraph1 = models.TextField(blank=True, help_text="First paragraph")
    why_choose_paragraph2 = models.TextField(blank=True, help_text="Second paragraph")
    why_choose_paragraph3 = models.TextField(blank=True, help_text="Third paragraph")
    why_choose_image = models.ImageField(upload_to='services/employee-benefit-plan-audit/', blank=True, null=True)

    # ── PRICING SECTION ──
    pricing_title = models.CharField(max_length=255, blank=True)
    pricing_note = models.TextField(blank=True, help_text="Note displayed below pricing cards, e.g. info about multiple companies sharing a plan.")

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True)
    cta_description = models.TextField(blank=True)
    cta_button_text = models.CharField(max_length=100, blank=True)
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Employee Benefit Plan Audit Page"
        verbose_name_plural = "Employee Benefit Plan Audit Page"

    def __str__(self):
        return self.page_name or "Employee Benefit Plan Audit Page"


class PlanType(models.Model):
    """Types of plans (401k, 403b, etc.)"""
    page = models.ForeignKey(EmployeeBenefitPlanAuditPage, on_delete=models.CASCADE, related_name='plan_types')
    title = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Plan Type"
        verbose_name_plural = "Plan Types"

    def __str__(self):
        return self.title


class Solution(models.Model):
    """Solutions we provide items"""
    page = models.ForeignKey(EmployeeBenefitPlanAuditPage, on_delete=models.CASCADE, related_name='solutions')
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Solution"
        verbose_name_plural = "Solutions"

    def __str__(self):
        return self.description[:50]


class WhyChoosePoint(models.Model):
    """Why Choose Harshwal bullet points"""
    page = models.ForeignKey(EmployeeBenefitPlanAuditPage, on_delete=models.CASCADE, related_name='why_choose_points')
    text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Why Choose Point"
        verbose_name_plural = "Why Choose Points"

    def __str__(self):
        return self.text


class PricingCard(models.Model):
    """Pricing section cards"""
    page = models.ForeignKey(EmployeeBenefitPlanAuditPage, on_delete=models.CASCADE, related_name='pricing_cards')
    title = models.CharField(max_length=255, blank=True, help_text="Leave blank for cards with only description")
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Pricing Card"
        verbose_name_plural = "Pricing Cards"

    def __str__(self):
        return self.title or self.description[:50]


# ==========================================
# INDIRECT COST AUTOMATION PAGE MODELS
# ==========================================

class IndirectCostAutomationPage(models.Model):
    """Main page content for Indirect Cost Automation"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Indirect Cost Automation')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True)
    hero_title = models.CharField(max_length=255, blank=True)
    hero_subtitle = models.TextField(blank=True)
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: INTRO SECTION (5 paragraphs) ──
    intro_label = models.CharField(max_length=255, blank=True)
    intro_title = models.CharField(max_length=255, blank=True)
    intro_paragraph1 = models.TextField(blank=True, help_text="What is indirect cost")
    intro_paragraph2 = models.TextField(blank=True, help_text="Federal/state grants info")
    intro_paragraph3 = models.TextField(blank=True, help_text="Complexity of managing")
    intro_paragraph4 = models.TextField(blank=True, help_text="Harshwal's solution intro")
    intro_paragraph5 = models.TextField(blank=True, help_text="Software customization")
    intro_image = models.ImageField(upload_to='services/indirect-cost-automation/', blank=True, null=True)

    # ── SCREEN 2: TECHNOLOGY STRATEGIES SECTION ──
    strategies_label = models.CharField(max_length=255, blank=True)
    strategies_title = models.CharField(max_length=500, blank=True)
    strategies_paragraph1 = models.TextField(blank=True, help_text="First paragraph")
    strategies_paragraph2 = models.TextField(blank=True, help_text="Second paragraph")
    strategies_image = models.ImageField(upload_to='services/indirect-cost-automation/', blank=True, null=True)

    # ── SCREEN 3: FEATURES SECTION ──
    features_label = models.CharField(max_length=255, blank=True)
    features_title = models.CharField(max_length=500, blank=True)
    features_note = models.TextField(blank=True, help_text="Closing paragraph below feature cards")

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True)
    cta_description = models.TextField(blank=True)
    cta_button_text = models.CharField(max_length=100, blank=True)
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Indirect Cost Automation Page"
        verbose_name_plural = "Indirect Cost Automation Page"

    def __str__(self):
        return self.page_name or "Indirect Cost Automation Page"


class ICAFeature(models.Model):
    """Feature cards for ICA page (Screen 3)"""
    page = models.ForeignKey(IndirectCostAutomationPage, on_delete=models.CASCADE, related_name='features')
    title = models.CharField(max_length=255)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Feature"
        verbose_name_plural = "Features"

    def __str__(self):
        return self.title


# ==========================================
# INFORMATION TECHNOLOGY PAGE MODELS
# ==========================================

class InformationTechnologyPage(models.Model):
    """Main page content for Information Technology"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Information Technology')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True)
    hero_title = models.CharField(max_length=255, blank=True)
    hero_subtitle = models.TextField(blank=True)
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: ACCOUNTING & FINANCE IT SERVICES ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=255, blank=True)
    screen1_paragraph1 = models.TextField(blank=True, help_text="In today's high-tech world...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="Harshwal also has new AI tools...")
    screen1_image = models.ImageField(upload_to='services/information-technology/', blank=True, null=True)

    # ── SCREEN 2: RIGHT ACCOUNTING IT ARCHITECTURES ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_title = models.CharField(max_length=255, blank=True)
    screen2_paragraph1 = models.TextField(blank=True, help_text="Choosing both the hardware and software...")
    screen2_paragraph2 = models.TextField(blank=True, help_text="In the contemporary world, data has become...")
    screen2_paragraph3 = models.TextField(blank=True, help_text="Technology issues of one kind or another...")
    screen2_paragraph4 = models.TextField(blank=True, help_text="At Harshwal & Company LLP, our hands-on experience...")
    screen2_paragraph5 = models.TextField(blank=True, help_text="Along with years of expertise and experience...")
    screen2_image = models.ImageField(upload_to='services/information-technology/', blank=True, null=True)

    # ── SCREEN 3: IT SERVICES EXPERT SUPPORT ──
    screen3_label = models.CharField(max_length=255, blank=True)
    screen3_title = models.CharField(max_length=255, blank=True)
    screen3_paragraph = models.TextField(blank=True, help_text="Harshwal & Company LLP has hands-on experience...")

    # ── SCREEN 4: ACCOUNTING & MANAGEMENT SOFTWARE ──
    screen4_label = models.CharField(max_length=255, blank=True)
    screen4_title = models.CharField(max_length=255, blank=True)

    # ── SCREEN 5: TECHNOLOGY CONSULTING COVERS ──
    screen5_label = models.CharField(max_length=255, blank=True)
    screen5_title = models.CharField(max_length=255, blank=True)
    screen5_note = models.TextField(blank=True, help_text="If you have a special need for software...")

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True)
    cta_description = models.TextField(blank=True)
    cta_button_text = models.CharField(max_length=100, blank=True)
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Information Technology Page"
        verbose_name_plural = "Information Technology Page"

    def __str__(self):
        return self.page_name or "Information Technology Page"


class ITBenefit(models.Model):
    """Screen 1 benefit points (Eliminate calculations, Lower error margins, etc.)"""
    page = models.ForeignKey(InformationTechnologyPage, on_delete=models.CASCADE, related_name='benefits')
    text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Benefit Point"
        verbose_name_plural = "Benefit Points"

    def __str__(self):
        return self.text


class ITExpertiseApp(models.Model):
    """Screen 3 applications (Microsoft Dynamics, QuickBooks, etc.)"""
    page = models.ForeignKey(InformationTechnologyPage, on_delete=models.CASCADE, related_name='expertise_apps')
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Expertise Application"
        verbose_name_plural = "Expertise Applications"

    def __str__(self):
        return self.name


class ITSoftwareProduct(models.Model):
    """Screen 4 software products (QuickStart, DinkumFund, etc.)"""
    page = models.ForeignKey(InformationTechnologyPage, on_delete=models.CASCADE, related_name='software_products')
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Software Product"
        verbose_name_plural = "Software Products"

    def __str__(self):
        return self.name


class ITConsultingService(models.Model):
    """Screen 5 consulting services (Disaster Recovery, Server Management, etc.)"""
    page = models.ForeignKey(InformationTechnologyPage, on_delete=models.CASCADE, related_name='consulting_services')
    name = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Consulting Service"
        verbose_name_plural = "Consulting Services"

    def __str__(self):
        return self.name

# ==========================================
# IT SECURITY AUDIT PAGE MODELS
# ==========================================

class ITSecurityAuditPage(models.Model):
    """Main page content for IT Security Audit"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='IT Security Audit')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True)
    hero_title = models.CharField(max_length=255, blank=True)
    hero_subtitle = models.TextField(blank=True)
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: IT SECURITY AUDIT INTRO (4 paragraphs) ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=255, blank=True)
    screen1_paragraph1 = models.TextField(blank=True, help_text="IT Audits are required to evaluate...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="Today's digital world requires...")
    screen1_paragraph3 = models.TextField(blank=True, help_text="We offer complete and properly designed...")
    screen1_paragraph4 = models.TextField(blank=True, help_text="The IT audit service by Harshwal helps...")
    screen1_image = models.ImageField(upload_to='services/it-security-audit/', blank=True, null=True)

    # ── SCREEN 2: SERVICES WE PROVIDE ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_title = models.CharField(max_length=255, blank=True)

    # ── SCREEN 3: WHY CHOOSE US ──
    screen3_label = models.CharField(max_length=255, blank=True)
    screen3_title = models.CharField(max_length=255, blank=True)

    # ── SCREEN 4: CTA SECTION ──
    screen4_title = models.CharField(max_length=255, blank=True)
    screen4_paragraph = models.TextField(blank=True, help_text="Ask Harshwal & Company LLP about...")
    screen4_button_text = models.CharField(max_length=100, blank=True)
    screen4_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "IT Security Audit Page"
        verbose_name_plural = "IT Security Audit Page"

    def __str__(self):
        return self.page_name or "IT Security Audit Page"


class ITSecurityService(models.Model):
    """Screen 2 services (Social Engineering, Risk Management, etc.)"""
    page = models.ForeignKey(ITSecurityAuditPage, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Service"
        verbose_name_plural = "Services"

    def __str__(self):
        return self.name


class ITSecurityWhyChoose(models.Model):
    """Screen 3 why choose us points (title + description)"""
    page = models.ForeignKey(ITSecurityAuditPage, on_delete=models.CASCADE, related_name='why_choose_points')
    title = models.CharField(max_length=255)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Why Choose Point"
        verbose_name_plural = "Why Choose Points"

    def __str__(self):
        return self.title


# ==========================================
# SAGE INTACCT PAGE MODELS
# ==========================================

# class SageIntacctPage(models.Model):
#     """Main page content for Sage Intacct"""

#     # ── PAGE SETTINGS ──
#     page_name = models.CharField(max_length=255, blank=True, default='Sage Intacct')
#     is_active = models.BooleanField(default=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     # ── HERO SECTION ──
#     hero_breadcrumb = models.CharField(max_length=255, blank=True)
#     hero_title = models.CharField(max_length=255, blank=True)
#     hero_subtitle = models.TextField(blank=True)
#     hero_button_text = models.CharField(max_length=100, blank=True)
#     hero_button_link = models.CharField(max_length=500, blank=True)

#     # ── SCREEN 1: INTRO (2 paragraphs) ──
#     screen1_label = models.CharField(max_length=255, blank=True)
#     screen1_title = models.CharField(max_length=255, blank=True)
#     screen1_paragraph1 = models.TextField(blank=True, help_text="The new generation of auditing solutions...")
#     screen1_paragraph2 = models.TextField(blank=True, help_text="We empower firms to streamline...")
#     screen1_image = models.ImageField(upload_to='services/sage-intacct/', blank=True, null=True)

#     # ── SCREEN 2: SAGE INTEGRATION SERVICES (3 paragraphs) ──
#     screen2_label = models.CharField(max_length=255, blank=True)
#     screen2_title = models.CharField(max_length=255, blank=True)
#     screen2_paragraph1 = models.TextField(blank=True, help_text="Our financial solution-oriented product...")
#     screen2_paragraph2 = models.TextField(blank=True, help_text="We empower the financial practices...")
#     screen2_paragraph3 = models.TextField(blank=True, help_text="Timely and robust reports are developed...")
#     screen2_image = models.ImageField(upload_to='services/sage-intacct/', blank=True, null=True)

#     # ── SCREEN 3: SAGE TRAINING & SUPPORT (2 paragraphs) ──
#     screen3_label = models.CharField(max_length=255, blank=True)
#     screen3_title = models.CharField(max_length=255, blank=True)
#     screen3_paragraph1 = models.TextField(blank=True, help_text="Harshwal & Company LLP is dedicated...")
#     screen3_paragraph2 = models.TextField(blank=True, help_text="We offer extensive training...")
#     screen3_image = models.ImageField(upload_to='services/sage-intacct/', blank=True, null=True)

#     # ── CTA SECTION ──
#     cta_title = models.CharField(max_length=255, blank=True)
#     cta_description = models.TextField(blank=True)
#     cta_button_text = models.CharField(max_length=100, blank=True)
#     cta_button_link = models.CharField(max_length=500, blank=True)

#     class Meta:
#         verbose_name = "Sage Intacct Page"
#         verbose_name_plural = "Sage Intacct Page"

#     def __str__(self):
#         return self.page_name or "Sage Intacct Page"



# ==========================================
# SAGE INTACCT PAGE MODELS
# ==========================================
class SageIntacctPage(models.Model):
    page_name = models.CharField(max_length=255, blank=True, default='Sage Intacct')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Hero Section
    hero_breadcrumb = models.CharField(max_length=255, blank=True)
    hero_title = models.CharField(max_length=255, blank=True)
    hero_subtitle = RichTextField(blank=True)  # Changed
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # Screen 1
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=255, blank=True)
    screen1_paragraph1 = RichTextField(blank=True, help_text="The new generation of auditing solutions...")  # Changed
    screen1_paragraph2 = RichTextField(blank=True, help_text="We empower firms to streamline...")  # Changed
    screen1_image = models.ImageField(upload_to='services/sage-intacct/', blank=True, null=True)

    # Screen 2
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_title = models.CharField(max_length=255, blank=True)
    screen2_paragraph1 = RichTextField(blank=True, help_text="Our financial solution-oriented product...")  # Changed
    screen2_paragraph2 = RichTextField(blank=True, help_text="We empower the financial practices...")  # Changed
    screen2_paragraph3 = RichTextField(blank=True, help_text="Timely and robust reports are developed...")  # Changed
    screen2_image = models.ImageField(upload_to='services/sage-intacct/', blank=True, null=True)

    # Screen 3
    screen3_label = models.CharField(max_length=255, blank=True)
    screen3_title = models.CharField(max_length=255, blank=True)
    screen3_paragraph1 = RichTextField(blank=True, help_text="Harshwal & Company LLP is dedicated...")  # Changed
    screen3_paragraph2 = RichTextField(blank=True, help_text="We offer extensive training...")  # Changed
    screen3_image = models.ImageField(upload_to='services/sage-intacct/', blank=True, null=True)

    # CTA Section
    cta_title = models.CharField(max_length=255, blank=True)
    cta_description = RichTextField(blank=True)  # Changed
    cta_button_text = models.CharField(max_length=100, blank=True)
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Sage Intacct Page"
        verbose_name_plural = "Sage Intacct Page"

    def __str__(self):
        return self.page_name or "Sage Intacct Page"




# ==========================================
# SECURITY PAGE MODELS
# ==========================================

class SecurityPage(models.Model):
    """Main page content for Security/Cybersecurity"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Security')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True)
    hero_title = models.CharField(max_length=500, blank=True, help_text="We Offer Broad Range of Information Technology & Security...")
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: INTRO ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=255, blank=True)
    screen1_paragraph1 = models.TextField(blank=True, help_text="Every day, hackers are employing...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="Our elite team of network security experts...")
    screen1_benefits_title = models.CharField(max_length=255, blank=True, help_text="Our Security Assessment Services can help...")
    screen1_image = models.ImageField(upload_to='services/security/', blank=True, null=True)

    # ── SCREEN 2: OUR PRIMARY GOAL ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_title = models.CharField(max_length=255, blank=True, help_text="Our Primary Goal")
    screen2_paragraph = models.TextField(blank=True, help_text="The primary goal of Harshwal & Company LLP...")
    screen2_focus_title = models.CharField(max_length=255, blank=True, help_text="We focus on:")
    screen2_objective = models.TextField(blank=True, help_text="Our Objective for An IT Assessment...")
    screen2_image = models.ImageField(upload_to='services/security/', blank=True, null=True)

    # ── SCREEN 3: IT AUDIT PROCESS ──
    screen3_label = models.CharField(max_length=255, blank=True)
    screen3_title = models.CharField(max_length=255, blank=True, help_text="The IT Audit Process Involves...")

    # ── SCREEN 4: DELIVERABLES & TOOLS ──
    screen4_label = models.CharField(max_length=255, blank=True)
    screen4_deliverables_title = models.CharField(max_length=255, blank=True, help_text="Security Assessment Deliverables")
    screen4_tools_title = models.CharField(max_length=255, blank=True, help_text="Advanced Tools for Advanced Threats")
    screen4_tools_link_text = models.CharField(max_length=255, blank=True, help_text="More About Us")
    screen4_tools_link_url = models.CharField(max_length=500, blank=True)

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True)
    cta_description = models.TextField(blank=True)
    cta_button_text = models.CharField(max_length=100, blank=True)
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Security Page"
        verbose_name_plural = "Security Page"

    def __str__(self):
        return self.page_name or "Security Page"


class SecurityBenefit(models.Model):
    """Screen 1 benefits (Secure your data, Protect integrity, etc.)"""
    page = models.ForeignKey(SecurityPage, on_delete=models.CASCADE, related_name='benefits')
    text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Benefit"
        verbose_name_plural = "Benefits"

    def __str__(self):
        return self.text


class SecurityFocusPoint(models.Model):
    """Screen 2 focus points (Executive overview, Detailed approach, etc.)"""
    page = models.ForeignKey(SecurityPage, on_delete=models.CASCADE, related_name='focus_points')
    text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Focus Point"
        verbose_name_plural = "Focus Points"

    def __str__(self):
        return self.text


class SecurityAuditProcess(models.Model):
    """Screen 3 audit process items (Digital Footprint, External Network Penetration, etc.)"""
    page = models.ForeignKey(SecurityPage, on_delete=models.CASCADE, related_name='audit_processes')
    title = models.CharField(max_length=255)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Audit Process"
        verbose_name_plural = "Audit Processes"

    def __str__(self):
        return self.title


class SecurityDeliverable(models.Model):
    """Screen 4 deliverables (Executive overview, Detailed approach, etc.)"""
    page = models.ForeignKey(SecurityPage, on_delete=models.CASCADE, related_name='deliverables')
    text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Deliverable"
        verbose_name_plural = "Deliverables"

    def __str__(self):
        return self.text


class SecurityTool(models.Model):
    """Screen 4 advanced tools (User & Entity Behavior Analytics, DDoS Protection, etc.)"""
    page = models.ForeignKey(SecurityPage, on_delete=models.CASCADE, related_name='tools')
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Advanced Tool"
        verbose_name_plural = "Advanced Tools"

    def __str__(self):
        return self.name

# ==========================================
# SYLOGIST PAGE MODELS
# ==========================================

class SylogistPage(models.Model):
    """Main page content for Sylogist"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Sylogist')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True)
    hero_title = models.CharField(max_length=255, blank=True, help_text="Sylogist and Microsoft Dynamics 365")
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: SYLOGIST IMPLEMENTATION ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=255, blank=True, help_text="Sylogist Implementation")
    screen1_paragraph1 = models.TextField(blank=True, help_text="Sylogist is a software company that provides...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="Harshwal's team of experienced CPAs...")
    screen1_paragraph3 = models.TextField(blank=True, help_text="With Sylogy software solutions, Harshwal can help...")
    screen1_image = models.ImageField(upload_to='services/sylogist/', blank=True, null=True)

    # ── SCREEN 2: EMPOWERING MISSIONS ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_title = models.CharField(max_length=255, blank=True, help_text="Empowering Missions with Sylogist Mission ERP")
    screen2_paragraph1 = models.TextField(blank=True, help_text="Sylogist is a notable Software as a Service...")
    screen2_paragraph2 = models.TextField(blank=True, help_text="Included in the Sylogist suite of applications...")
    screen2_image = models.ImageField(upload_to='services/sylogist/', blank=True, null=True)

    # ── SCREEN 3: MICROSOFT DYNAMICS 365 ──
    screen3_label = models.CharField(max_length=255, blank=True)
    screen3_title = models.CharField(max_length=255, blank=True, help_text="Microsoft Dynamics 365: Transforming Business Management")
    screen3_paragraph = models.TextField(blank=True, help_text="Microsoft Dynamics 365 Business Central stands as...")
    screen3_image = models.ImageField(upload_to='services/sylogist/', blank=True, null=True)

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True)
    cta_description = models.TextField(blank=True)
    cta_button_text = models.CharField(max_length=100, blank=True)
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Sylogist Page"
        verbose_name_plural = "Sylogist Page"

    def __str__(self):
        return self.page_name or "Sylogist Page"


class SylogistModule(models.Model):
    """Screen 3 modules (Financial Management, CRM, Project Management, etc.)"""
    page = models.ForeignKey(SylogistPage, on_delete=models.CASCADE, related_name='modules')
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Dynamics 365 Module"
        verbose_name_plural = "Dynamics 365 Modules"

    def __str__(self):
        return self.name

# ==========================================
# ABOUT US PAGE MODELS
# ==========================================

class AboutUsPage(models.Model):
    """Main page content for About Us"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='About Us')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True, help_text="e.g. ABOUT US")
    hero_tagline = models.CharField(max_length=255, blank=True, help_text="Redefining Financial Clarity for a Complex World.")
    hero_title = models.TextField(blank=True, help_text="Beyond the Balance Sheet: Strategic Intelligence...")
    hero_subtitle = models.TextField(blank=True, help_text="We don't just audit; Harshwal & Company LLP creates...")
    hero_button_text = models.CharField(max_length=100, blank=True, help_text="Meet Your New Strategic Partner")
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: OUR STORY (3 paragraphs) ──
    screen1_label = models.CharField(max_length=255, blank=True, help_text="OUR STORY")
    screen1_title = models.CharField(max_length=255, blank=True, help_text="Built on Precision. Driven by Innovation.")
    screen1_paragraph1 = models.TextField(blank=True, help_text="Harshwal & Company LLP began in San Diego in 2009...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="As part of this business model, we recognized...")
    screen1_paragraph3 = models.TextField(blank=True, help_text="Over the past 15+ years, we have transitioned...")
    screen1_image = models.ImageField(upload_to='about/', blank=True, null=True)

    # ── SCREEN 2: OUR MISSION & VALUES ──
    screen2_label = models.CharField(max_length=255, blank=True, help_text="OUR MISSION & VALUES")
    screen2_title = models.CharField(max_length=255, blank=True, help_text="The Harshwal Standard.")
    screen2_subtitle = models.TextField(blank=True, help_text="Our goal is to deliver Total Quality Management...")
    screen2_image = models.ImageField(upload_to='about/', blank=True, null=True)

    # ── SCREEN 3: WHO WE SERVE ──
    screen3_label = models.CharField(max_length=255, blank=True, help_text="WHO WE SERVE")
    screen3_title = models.CharField(max_length=255, blank=True, help_text="Specialized Expertise. National Reach.")
    screen3_subtitle = models.TextField(blank=True, help_text="We are not generalists. We are specialists...")

    # ── SCREEN 4: THE LEADERSHIP ──
    screen4_label = models.CharField(max_length=255, blank=True, help_text="THE LEADERSHIP")
    screen4_title = models.CharField(max_length=255, blank=True, help_text="Expertise at the Helm.")
    screen4_leader_name = models.CharField(max_length=255, blank=True, help_text="Sanwar Harshwal, CPA, CIA, CISA, CFE")
    screen4_leader_role = models.CharField(max_length=255, blank=True, help_text="Managing Partner")
    screen4_paragraph1 = models.TextField(blank=True, help_text="Our company is built around a leadership team...")
    screen4_paragraph2 = models.TextField(blank=True, help_text="By taking a cross-disciplinary view...")
    screen4_leader_image = models.ImageField(upload_to='about/', blank=True, null=True)

    # ── SCREEN 5: WHY CHOOSE US ──
    screen5_label = models.CharField(max_length=255, blank=True, help_text="WHY CHOOSE US")
    screen5_title = models.CharField(max_length=255, blank=True, help_text='The "Harshwal Advantage"')
    screen5_subtitle = models.TextField(blank=True, help_text="Through a combination of in-depth regulatory knowledge...")

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True, help_text="Ready to Elevate Your Financial Strategy?")
    cta_description = models.TextField(blank=True, help_text='Stop settling for "compliant."...')
    cta_button_text = models.CharField(max_length=100, blank=True, help_text="Schedule a Consultation")
    cta_button_link = models.CharField(max_length=500, blank=True)
    cta_button2_text = models.CharField(max_length=100, blank=True, help_text="View Our Services")
    cta_button2_link = models.CharField(max_length=500, blank=True)

    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    seo_meta_description = models.TextField(blank=True)
    seo_keywords = models.TextField(blank=True)

    class Meta:
        verbose_name = "About Us Page"
        verbose_name_plural = "About Us Page"

    def __str__(self):
        return self.page_name or "About Us Page"


class AboutValue(models.Model):
    """Screen 2 values (Integrity, Technological Efficiency, Cultural Awareness)"""
    page = models.ForeignKey(AboutUsPage, on_delete=models.CASCADE, related_name='values')
    title = models.CharField(max_length=255)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Value"
        verbose_name_plural = "Values"

    def __str__(self):
        return self.title


class AboutClientType(models.Model):
    """Screen 3 client types (Tribal Governments, Housing Authorities, etc.)"""
    page = models.ForeignKey(AboutUsPage, on_delete=models.CASCADE, related_name='client_types')
    title = models.CharField(max_length=255)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Client Type"
        verbose_name_plural = "Client Types"

    def __str__(self):
        return self.title


class AboutAdvantage(models.Model):
    """Screen 5 advantages (Improving Audit Efficiency, Predictable Fees, Ongoing Support)"""
    page = models.ForeignKey(AboutUsPage, on_delete=models.CASCADE, related_name='advantages')
    title = models.CharField(max_length=255)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Advantage"
        verbose_name_plural = "Advantages"

    def __str__(self):
        return self.title

# ==========================================
# TAX PREPARATION SERVICES PAGE MODELS
# ==========================================

class TaxPreparationPage(models.Model):
    """Main page content for Tax Preparation Services"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Tax Preparation Services')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True, help_text="SERVICES, TAX PREPARATION SERVICES")
    hero_title = models.CharField(max_length=500, blank=True, help_text="We Offer Highly Reliable Tax Preparation and Planning Services")
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: INTRO (4 paragraphs) ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=255, blank=True, help_text="Tax Preparation and Planning Services")
    screen1_paragraph1 = models.TextField(blank=True, help_text="Tax preparation can either cost the taxpayer money...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="The work of preparing taxes requires a systematic approach...")
    screen1_paragraph3 = models.TextField(blank=True, help_text="Harshwal is a partner that will stand with you...")
    screen1_paragraph4 = models.TextField(blank=True, help_text="All individuals and organizations should engage...")
    screen1_paragraph5 = models.TextField(blank=True, help_text="Following the tax code and taking the advice...")
    screen1_image = models.ImageField(upload_to='services/tax-preparation/', blank=True, null=True)

    # ── SCREEN 2: TAX FILING SERVICES (2 paragraphs) ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_title = models.CharField(max_length=255, blank=True, help_text="Tax Filing Services - Tax Return Services")
    screen2_paragraph1 = models.TextField(blank=True, help_text="Our expert and professional tax preparers...")
    screen2_paragraph2 = models.TextField(blank=True, help_text="Harshwal & Company LLP is a CPA firm that serves...")
    screen2_image = models.ImageField(upload_to='services/tax-preparation/', blank=True, null=True)

    # ── SCREEN 3: OUR TAX SERVICES ──
    screen3_label = models.CharField(max_length=255, blank=True, help_text="OUR TAX SERVICES INCLUDE")
    screen3_title = models.CharField(max_length=255, blank=True, help_text="A Wide Range of Service Areas")

    # ── SCREEN 4: VALUE OF TAX PREPARATION ──
    screen4_label = models.CharField(max_length=255, blank=True)
    screen4_title = models.CharField(max_length=500, blank=True, help_text="The Value of Good Tax Preparation and Planning Services")
    screen4_paragraph = models.TextField(blank=True, help_text="Retaining professional tax preparation services...")
    screen4_image = models.ImageField(upload_to='services/tax-preparation/', blank=True, null=True)

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True, help_text="Get Started with Harshwal")
    cta_description = models.TextField(blank=True, help_text="Ask Harshwal & Company LLP about how to get...")
    cta_button_text = models.CharField(max_length=100, blank=True, help_text="Contact Us")
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Tax Preparation Page"
        verbose_name_plural = "Tax Preparation Page"

    def __str__(self):
        return self.page_name or "Tax Preparation Page"


class TaxServiceItem(models.Model):
    """Screen 3 tax service items (Income Tax, International Tax, etc.)"""
    page = models.ForeignKey(TaxPreparationPage, on_delete=models.CASCADE, related_name='tax_services')
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Tax Service"
        verbose_name_plural = "Tax Services"

    def __str__(self):
        return self.name

# ==========================================
# VIRTUAL AUDIT SERVICES PAGE MODELS
# ==========================================

class VirtualAuditPage(models.Model):
    """Main page content for Virtual Audit Services"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Virtual Audit Services')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True, help_text="SERVICES, VIRTUAL SERVICES")
    hero_title = models.CharField(max_length=500, blank=True, help_text="Virtual Audit Services")
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: INTRO (2 paragraphs + benefits title + 4 benefits) ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=255, blank=True, help_text="Remote Audit Services - Hire Virtual Auditor")
    screen1_paragraph1 = models.TextField(blank=True, help_text="Virtual Audit Services are one of the most preferred...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="At Harshwal, we have a proficient team of professionals...")
    screen1_benefits_title = models.CharField(max_length=255, blank=True, help_text="Benefits of a Virtual Audit:")
    screen1_image = models.ImageField(upload_to='services/virtual-audit/', blank=True, null=True)

    # ── SCREEN 2: TECHNOLOGY & SERVICES (1 paragraph + services title) ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_paragraph = models.TextField(blank=True, help_text="Harshwal is well equipped with technologies like virtual servers...")
    screen2_services_title = models.CharField(max_length=500, blank=True, help_text="A wide range of remote audit services are offered...")
    screen2_image = models.ImageField(upload_to='services/virtual-audit/', blank=True, null=True)

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True, help_text="Get Started with Harshwal")
    cta_description = models.TextField(blank=True, help_text="Ask Harshwal & Company LLP about how to get professional...")
    cta_button_text = models.CharField(max_length=100, blank=True, help_text="Contact Us")
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Virtual Audit Page"
        verbose_name_plural = "Virtual Audit Page"

    def __str__(self):
        return self.page_name or "Virtual Audit Page"


class VirtualAuditBenefit(models.Model):
    """Screen 1 benefits (4 items)"""
    page = models.ForeignKey(VirtualAuditPage, on_delete=models.CASCADE, related_name='benefits')
    text = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Benefit"
        verbose_name_plural = "Benefits"

    def __str__(self):
        return self.text[:60]


class VirtualAuditServiceType(models.Model):
    """Screen 2 audit service types (7 items)"""
    page = models.ForeignKey(VirtualAuditPage, on_delete=models.CASCADE, related_name='service_types')
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Service Type"
        verbose_name_plural = "Service Types"

    def __str__(self):
        return self.name

# ==========================================
# VIRTUAL BOOKKEEPING SERVICES PAGE MODELS
# ==========================================

class VirtualBookkeepingPage(models.Model):
    """Main page content for Virtual Bookkeeping Services"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Virtual Bookkeeping Services')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True, help_text="SERVICES, VIRTUAL BOOKKEEPING")
    hero_title = models.CharField(max_length=500, blank=True, help_text="Virtual Bookkeeping Services You Can Rely On")
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: INTRO (7 paragraphs) ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=500, blank=True, help_text="Outsourced | Virtual Bookkeeping Services - Hire a Virtual Bookkeeper")
    screen1_paragraph1 = models.TextField(blank=True, help_text="Virtual bookkeeping cannot only save either small or medium...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="The main advantage of a virtual bookkeeper is that...")
    screen1_paragraph3 = models.TextField(blank=True, help_text="Often service providers and business owners are expert...")
    screen1_paragraph4 = models.TextField(blank=True, help_text="Our firm, Harshwal & Company, has been serving clients since 2009...")
    screen1_paragraph5 = models.TextField(blank=True, help_text="Finding a well-suited, skilled, and faithful virtual bookkeeper...")
    screen1_paragraph6 = models.TextField(blank=True, help_text="Harshwal & Company LLP is a US-based accounting and bookkeeping firm...")
    screen1_image = models.ImageField(upload_to='services/virtual-bookkeeping/', blank=True, null=True)

    # ── SCREEN 2: ADVANTAGES ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_title = models.CharField(max_length=500, blank=True, help_text="Advantages that a client can access from our virtual bookkeeping services:")

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True, help_text="Get Started with Harshwal")
    cta_description = models.TextField(blank=True)
    cta_button_text = models.CharField(max_length=100, blank=True, help_text="Contact Us")
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Virtual Bookkeeping Page"
        verbose_name_plural = "Virtual Bookkeeping Page"

    def __str__(self):
        return self.page_name or "Virtual Bookkeeping Page"


class BookkeepingAdvantage(models.Model):
    """Screen 2 advantages (7 items)"""
    page = models.ForeignKey(VirtualBookkeepingPage, on_delete=models.CASCADE, related_name='advantages')
    text = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Advantage"
        verbose_name_plural = "Advantages"

    def __str__(self):
        return self.text[:60]

# ==========================================
# VIRTUAL BUSINESS MANAGER PAGE MODELS
# ==========================================

class VirtualBusinessManagerPage(models.Model):
    """Main page content for Virtual Business Manager"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Virtual Business Manager')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True, help_text="SERVICES, VIRTUAL SERVICES")
    hero_title = models.CharField(max_length=500, blank=True, help_text="Virtual Business Manager")
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: INTRO (2 paragraphs) ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=500, blank=True, help_text="Hire a Virtual Business | Finance Manager")
    screen1_paragraph1 = models.TextField(blank=True, help_text="A business manager is an individual that possesses the authority...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="The world of accounting and finance is changing so rapidly...")
    screen1_image = models.ImageField(upload_to='services/virtual-business-manager/', blank=True, null=True)

    # ── SCREEN 2: ABOUT HARSHWAL (2 paragraphs) ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_paragraph1 = models.TextField(blank=True, help_text="Harshwal & Company LLP is an accounting firm located in San Diego...")
    screen2_paragraph2 = models.TextField(blank=True, help_text="When business owners feel like they cannot grow their business...")
    screen2_image = models.ImageField(upload_to='services/virtual-business-manager/', blank=True, null=True)

    # ── SCREEN 3: BENEFITS ──
    screen3_label = models.CharField(max_length=255, blank=True)
    screen3_title = models.CharField(max_length=500, blank=True, help_text="Benefits that can be realized by accessing the services from Virtual Business Manager:")

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True, help_text="Get Started with Harshwal")
    cta_description = models.TextField(blank=True, help_text="Ask Harshwal & Company LLP about how to get professional...")
    cta_button_text = models.CharField(max_length=100, blank=True, help_text="Contact Us")
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Virtual Business Manager Page"
        verbose_name_plural = "Virtual Business Manager Page"

    def __str__(self):
        return self.page_name or "Virtual Business Manager Page"


class BusinessManagerBenefit(models.Model):
    """Screen 3 benefits (6 items)"""
    page = models.ForeignKey(VirtualBusinessManagerPage, on_delete=models.CASCADE, related_name='benefits')
    text = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Benefit"
        verbose_name_plural = "Benefits"

    def __str__(self):
        return self.text[:60]

# ==========================================
# VIRTUAL CFO SERVICES PAGE MODELS
# ==========================================

class VirtualCFOPage(models.Model):
    """Main page content for Virtual CFO Services"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Virtual CFO Services')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True, help_text="SERVICES, VIRTUAL SERVICES")
    hero_tagline = models.CharField(max_length=255, blank=True, help_text="We Offer Top Rated")
    hero_title = models.CharField(max_length=500, blank=True, help_text="Virtual CFO Services")
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: INTRO (5 paragraphs) ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=500, blank=True)
    screen1_paragraph1 = models.TextField(blank=True, help_text="The world of accounting and finance is changing so rapidly...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="A Virtual CFO (chief financial officer) is an entity...")
    screen1_paragraph3 = models.TextField(blank=True, help_text="Clients who are looking for accounting assistance...")
    screen1_paragraph4 = models.TextField(blank=True, help_text="Both the owners of businesses and the leaders...")
    screen1_paragraph5 = models.TextField(blank=True, help_text="HCLLP is here to help with the often difficult task...")
    screen1_image = models.ImageField(upload_to='services/virtual-cfo/', blank=True, null=True)

    # ── SCREEN 2: PRICING ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_title = models.CharField(max_length=255, blank=True, help_text="Our Virtual CFO Pricing")
    screen2_image = models.ImageField(upload_to='services/virtual-cfo/', blank=True, null=True)

    # ── SCREEN 3: SERVICES ──
    screen3_label = models.CharField(max_length=255, blank=True)
    screen3_title = models.CharField(max_length=500, blank=True, help_text="Best Virtual CFO Service Provider - Outsourced CFO Services...")
    screen3_paragraph = models.TextField(blank=True, help_text="Our Virtual CFO services will help you better manage...")
    screen3_services_title = models.CharField(max_length=500, blank=True, help_text="Services offered by Virtual CFO here at HCLLP:")

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True, help_text="Get Started with Harshwal")
    cta_description = models.TextField(blank=True, help_text="Ask Harshwal & Company LLP about how to get professional...")
    cta_button_text = models.CharField(max_length=100, blank=True, help_text="Contact Us")
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Virtual CFO Page"
        verbose_name_plural = "Virtual CFO Page"

    def __str__(self):
        return self.page_name or "Virtual CFO Page"


class VirtualCFOService(models.Model):
    """Screen 3 services (9 items)"""
    page = models.ForeignKey(VirtualCFOPage, on_delete=models.CASCADE, related_name='services')
    text = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "CFO Service"
        verbose_name_plural = "CFO Services"

    def __str__(self):
        return self.text[:60]

# ==========================================
# VIRTUAL FINANCIAL CONTROLLER PAGE MODELS
# ==========================================

class VirtualFinancialControllerPage(models.Model):
    """Main page content for Virtual Financial Controller"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Virtual Financial Controller')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True, help_text="SERVICES, VIRTUAL SERVICES")
    hero_tagline = models.CharField(max_length=255, blank=True, help_text="Hire Highly Expert")
    hero_title = models.CharField(max_length=500, blank=True, help_text="Virtual Financial Controller")
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: INTRO (6 paragraphs) ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=500, blank=True)
    screen1_paragraph1 = models.TextField(blank=True, help_text="A Financial Controller's job can be one of the most valuable...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="With Harshwal's superior virtual communication and technology tools...")
    screen1_paragraph3 = models.TextField(blank=True, help_text="The world of accounting and finance is changing so rapidly...")
    screen1_paragraph4 = models.TextField(blank=True, help_text="We can be in constant contact with administrators or business owners...")
    screen1_paragraph5 = models.TextField(blank=True, help_text="Business and non-profit organizations know that it is not always affordable...")
    screen1_paragraph6 = models.TextField(blank=True, help_text="Clients from across the United States are welcome...")
    screen1_image = models.ImageField(upload_to='services/virtual-financial-controller/', blank=True, null=True)

    # ── SCREEN 2: SERVICES ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_tagline = models.CharField(max_length=255, blank=True, help_text="We offer a broad range of")
    screen2_title = models.CharField(max_length=500, blank=True, help_text="Virtual Financial Controller Services")

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True, help_text="Get Started with Harshwal")
    cta_description = models.TextField(blank=True, help_text="Ask Harshwal & Company LLP about how to get a professional...")
    cta_button_text = models.CharField(max_length=100, blank=True, help_text="Contact Us")
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Virtual Financial Controller Page"
        verbose_name_plural = "Virtual Financial Controller Page"

    def __str__(self):
        return self.page_name or "Virtual Financial Controller Page"


class FinancialControllerService(models.Model):
    """Screen 2 services (4 items)"""
    page = models.ForeignKey(VirtualFinancialControllerPage, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Controller Service"
        verbose_name_plural = "Controller Services"

    def __str__(self):
        return self.name


class AccountingConsultingPage(models.Model):
    """Main page content for Accounting Consulting Services"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Accounting Consulting Services')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True, help_text="SERVICES")
    hero_title = models.CharField(max_length=500, blank=True, help_text="ACCOUNTING CONSULTING SERVICES")
    hero_subtitle = models.CharField(max_length=500, blank=True, help_text="Ask us for the expert assistance...")
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: INTRO ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_tagline = models.CharField(max_length=255, blank=True, help_text="WE OFFER COMPREHENSIVE RANGE OF")
    screen1_title = models.CharField(max_length=500, blank=True, help_text="Accounting Consultancy Services")
    screen1_paragraph = models.TextField(blank=True, help_text="A consultant offering accounting consulting services...")
    screen1_image = models.ImageField(upload_to='services/accounting-consulting/', blank=True, null=True)

    # ── SCREEN 2: INSIGHTS ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_title = models.CharField(max_length=500, blank=True, help_text="Accounting Consulting Services: Insights and Experience")
    screen2_paragraph = models.TextField(blank=True, help_text="A strong consultant shares unique insights...")
    screen2_image = models.ImageField(upload_to='services/accounting-consulting/', blank=True, null=True)

    # ── SCREEN 3: REASONS ──
    screen3_label = models.CharField(max_length=255, blank=True)
    screen3_tagline = models.CharField(max_length=255, blank=True, help_text="Reasons To Choose Us As Your")
    screen3_title = models.CharField(max_length=500, blank=True, help_text="Accounting Consulting Partner")

    # ── SCREEN 4: STANDARDIZATION ──
    screen4_label = models.CharField(max_length=255, blank=True)
    screen4_tagline = models.CharField(max_length=255, blank=True, help_text="A Partner In")
    screen4_title = models.CharField(max_length=500, blank=True, help_text="Accounting Standardization")
    screen4_paragraph1 = models.TextField(blank=True, help_text="A consultant does not have any authority...")
    screen4_paragraph2 = models.TextField(blank=True, help_text="The authenticity and credibility of the consultant...")
    screen4_image = models.ImageField(upload_to='services/accounting-consulting/', blank=True, null=True)

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True, help_text="Get Started with Harshwal")
    cta_description = models.TextField(blank=True, help_text="Ask Harshwal & Company LLP...")
    cta_button_text = models.CharField(max_length=100, blank=True, help_text="Contact Us")
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Accounting Consulting Page"
        verbose_name_plural = "Accounting Consulting Page"

    def __str__(self):
        return self.page_name or "Accounting Consulting Page"


class ConsultingReason(models.Model):
    """Screen 3 reasons (6 items)"""
    page = models.ForeignKey(AccountingConsultingPage, on_delete=models.CASCADE, related_name='reasons')
    title = models.CharField(max_length=255)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Consulting Reason"
        verbose_name_plural = "Consulting Reasons"

    def __str__(self):
        return self.title

# ==========================================
# CYBER SECURITY PAGE MODELS
# ==========================================

class CyberSecurityPage(models.Model):
    """Main page content for Cyber Security"""

    # ── PAGE SETTINGS ──
    page_name = models.CharField(max_length=255, blank=True, default='Cyber Security')
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── HERO SECTION ──
    hero_breadcrumb = models.CharField(max_length=255, blank=True, help_text="SERVICES")
    hero_title = models.CharField(max_length=500, blank=True, help_text="Cyber Security")
    hero_subtitle = models.CharField(max_length=500, blank=True, help_text="Secure your data and privacy...")
    hero_button_text = models.CharField(max_length=100, blank=True)
    hero_button_link = models.CharField(max_length=500, blank=True)

    # ── SCREEN 1: INTRO (5 paragraphs) ──
    screen1_label = models.CharField(max_length=255, blank=True)
    screen1_title = models.CharField(max_length=500, blank=True)
    screen1_paragraph1 = models.TextField(blank=True, help_text="Cyber Security, the science and practice...")
    screen1_paragraph2 = models.TextField(blank=True, help_text="Organizations and businesses of all sizes...")
    screen1_paragraph3 = models.TextField(blank=True, help_text="Our expert professionals have over a decade...")
    screen1_paragraph4 = models.TextField(blank=True, help_text="The professionals at Harshwal & Company LLP...")
    screen1_paragraph5 = models.TextField(blank=True, help_text="Our team of experts possess highest industry credentials...")
    screen1_image = models.ImageField(upload_to='services/cyber-security/', blank=True, null=True)

    # ── SCREEN 2: SERVICES ──
    screen2_label = models.CharField(max_length=255, blank=True)
    screen2_title = models.CharField(max_length=500, blank=True, help_text="Various Cybersecurity Services We Offer –")

    # ── SCREEN 3: WHY CHOOSE US ──
    screen3_label = models.CharField(max_length=255, blank=True)
    screen3_title = models.CharField(max_length=500, blank=True, help_text="Why choose us for cybersecurity services?")

    # ── CTA SECTION ──
    cta_title = models.CharField(max_length=255, blank=True, help_text="Get Started with Harshwal")
    cta_description = models.TextField(blank=True, help_text="Ask Harshwal & Company LLP...")
    cta_button_text = models.CharField(max_length=100, blank=True, help_text="Contact Us")
    cta_button_link = models.CharField(max_length=500, blank=True)


    # ── SEO ──
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO page title variable part (max 70 chars). Leave blank to use page default.")
    meta_description = models.TextField(blank=True, help_text="SEO meta description (max 170 chars). Leave blank to use hero subtitle.")
    class Meta:
        verbose_name = "Cyber Security Page"
        verbose_name_plural = "Cyber Security Page"

    def __str__(self):
        return self.page_name or "Cyber Security Page"


class CyberSecurityService(models.Model):
    """Screen 2 services (9 items)"""
    page = models.ForeignKey(CyberSecurityPage, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Cybersecurity Service"
        verbose_name_plural = "Cybersecurity Services"

    def __str__(self):
        return self.name


class CyberSecurityReason(models.Model):
    """Screen 3 why choose us reasons (5 items)"""
    page = models.ForeignKey(CyberSecurityPage, on_delete=models.CASCADE, related_name='reasons')
    text = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Why Choose Us Reason"
        verbose_name_plural = "Why Choose Us Reasons"

    def __str__(self):
        return self.text[:60]


# ─── News ──────────────────────────────────────────────────────────────────────

class News(models.Model):
    title       = models.CharField(max_length=250)
    slug        = models.SlugField(max_length=300, unique=True, blank=True)
    description = models.TextField(help_text='Short excerpt shown on the grid card')
    content     = RichTextUploadingField(blank=True, config_name='news_body', help_text='Full article body — supports images & formatting')
    image       = models.ImageField(upload_to='news/', blank=True, null=True)
    image_alt   = models.CharField(max_length=200, blank=True, help_text='Alt text for the cover image (for SEO and accessibility)')
    link        = models.URLField(blank=True, help_text='External link (opens instead of detail page)')
    date        = models.DateField(default=datetime.now, help_text='Publication date')
    is_active   = models.BooleanField(default=True)
    order       = models.PositiveIntegerField(default=0)
    meta_title  = models.CharField(max_length=70, blank=True, help_text='SEO title for this article (max 70 chars). Leave blank to use article title.')
    meta_description = models.TextField(blank=True, help_text='SEO meta description (max 170 chars). Leave blank to use article description.')
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', 'order']
        verbose_name = 'News'
        verbose_name_plural = 'News'

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)
            slug, n = base, 1
            while News.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base}-{n}'
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('blogs_detail', kwargs={'slug': self.slug})


class NewsPageSettings(models.Model):
    """Singleton — hero section settings for the /news/ page."""
    MEDIA_TYPE_CHOICES = [
        ('image',     'Background Image'),
        ('video_file','Uploaded Video File (MP4)'),
        ('video_url', 'Video Embed URL (YouTube / Vimeo)'),
    ]

    hero_title      = models.CharField(max_length=200, default='News & Insights')
    hero_subtitle   = models.TextField(blank=True, default='Stay updated with the latest from Harshwal & Company LLP')
    hero_background      = models.ImageField(upload_to='news/hero/', blank=True, null=True)
    hero_background_alt  = models.CharField(max_length=200, blank=True, help_text='Alt text for the hero background image (for SEO and accessibility)')
    hero_height     = models.CharField(
        max_length=20,
        choices=[
            ('100vh', 'Full Screen (100vh)'),
            ('70vh',  'Large (70vh)'),
            ('500px', 'Medium (500px)'),
            ('350px', 'Compact (350px)'),
        ],
        default='70vh',
    )
    hero_media_type = models.CharField(max_length=12, choices=MEDIA_TYPE_CHOICES, default='image')
    hero_video_file  = models.FileField(upload_to='news/hero/videos/', blank=True, null=True,
                                        help_text='Upload an MP4 video to use as hero background.')
    hero_video_url   = models.URLField(blank=True,
                                       help_text='YouTube or Vimeo embed URL (e.g. https://www.youtube.com/embed/VIDEO_ID)')
    hero_video_title = models.CharField(max_length=200, blank=True, help_text='Accessibility title for the hero video (used as title= on the iframe/video element)')
    meta_title       = models.CharField(max_length=70, blank=True, help_text='SEO page title variable part (max 70 chars). Leave blank to use hero title.')
    meta_description = models.TextField(blank=True, help_text='SEO meta description (max 170 chars). Leave blank to use hero subtitle.')

    class Meta:
        verbose_name = 'News Page Settings'
        verbose_name_plural = 'News Page Settings'

    def __str__(self):
        return 'News Page Settings'

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def video_embed_url(self):
        """Return autoplay-ready embed URL for YouTube / Vimeo."""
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


# ─── Blog / Magazine Slider ────────────────────────────────────────────────────

class BlogPost(models.Model):
    CATEGORY_CHOICES = [
        ('accounting',    'Accounting'),
        ('audit',         'Audit'),
        ('tax',           'Tax'),
        ('technology',    'Technology'),
        ('cybersecurity', 'Cybersecurity'),
        ('government',    'Government'),
        ('nonprofit',     'Nonprofit'),
        ('healthcare',    'Healthcare'),
        ('lifestyle',     'Lifestyle'),
        ('news',          'News'),
    ]

    title          = models.CharField(max_length=200)
    category       = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='news')
    author         = models.CharField(max_length=100, blank=True, default='Harshwal & Company')
    image          = models.ImageField(upload_to='blogs/')
    image_alt      = models.CharField(max_length=200, blank=True, help_text='Alt text for the blog post image (for SEO and accessibility)')
    description    = models.TextField(blank=True, help_text='Blog post description / summary shown on the card')
    published_date = models.DateField(null=True, blank=True, help_text='Publication date shown on the card (leave blank to hide)')
    link           = models.URLField(blank=True, help_text='URL opened when the card is clicked')
    is_active      = models.BooleanField(default=True)
    created_at     = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Blog Post'
        verbose_name_plural = 'Blog Posts'

    def __str__(self):
        return self.title


# ════════════════════════════════════════════════════════════════════════════
# SAMPLE HOMEPAGE UI — admin-editable content for the proposed homepage
# concept page (`/sample-homepage-ui/`). Each section below mirrors the
# corresponding part of `core/data/homepage_data.json` so the page can be
# fully managed via the admin panel just like the main homepage.
# ════════════════════════════════════════════════════════════════════════════


class SampleHeroSlide(models.Model):
    """Hero carousel slides for the sample homepage UI."""

    category = models.CharField(
        max_length=120, blank=True,
        help_text="Small eyebrow label above the headline (e.g., 'Audit & Assurance')",
    )
    title = models.CharField(max_length=200, help_text="Slide title — used for admin labels and alt text")
    tagline = models.CharField(max_length=400, help_text="Main headline shown on the slide")
    description = models.TextField(help_text="Subheading paragraph shown under the headline")

    button_text = models.CharField(max_length=100, blank=True, default="")
    button_link = models.CharField(max_length=200, blank=True, default="")
    button2_text = models.CharField(max_length=100, blank=True, default="")
    button2_link = models.CharField(max_length=200, blank=True, default="")

    image = models.ImageField(
        upload_to="sample_homepage/hero/", blank=True, null=True,
        help_text="Background image for this slide. Recommended: 1600x900px",
    )
    image_alt = models.CharField(max_length=200, blank=True, help_text="Alt text for the slide image")

    gradient_start = models.CharField(max_length=20, blank=True, default="#0d1b2a")
    gradient_end = models.CharField(max_length=20, blank=True, default="#1a3a5c")

    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Sample Homepage — Hero Slide"
        verbose_name_plural = "Sample Homepage — Hero Slides"

    def __str__(self) -> str:
        return f"{self.title} ({self.category})" if self.category else self.title


class SampleStat(models.Model):
    """Stats counter cards on the sample homepage UI."""

    number = models.CharField(max_length=30, help_text="The number (e.g., '15+', 'CPA-Led')")
    label = models.CharField(max_length=150, help_text="Label below the number")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Sample Homepage — Stat"
        verbose_name_plural = "Sample Homepage — Stats"

    def __str__(self) -> str:
        return f"{self.number} {self.label}"


class SampleAboutSection(models.Model):
    """Singleton — About / Value section on the sample homepage UI."""

    subtitle = models.CharField(
        max_length=200, default="How Harshwal & Company LLP Help",
        help_text="Small eyebrow label above the heading",
    )
    title = models.CharField(
        max_length=400,
        default='Welcome to Harshwal & Company LLP "We Make Accounting Predictable"',
        help_text="Main heading",
    )
    subheading = models.TextField(
        blank=True,
        help_text="Italic quote/subheading shown between the heading and body text",
    )
    description = RichTextField(help_text="Main body paragraphs (rich text)")

    feature1_title = models.CharField(max_length=200, blank=True, default="")
    feature1_text = models.CharField(max_length=400, blank=True, default="")
    feature2_title = models.CharField(max_length=200, blank=True, default="")
    feature2_text = models.CharField(max_length=400, blank=True, default="")

    button_text = models.CharField(max_length=100, blank=True, default="Learn More About Us")
    button_link = models.CharField(max_length=200, blank=True, default="/about/")

    image = models.ImageField(
        upload_to="sample_homepage/about/", blank=True, null=True,
        help_text="Side image (e.g., office photo). Recommended: 800x600px",
    )
    image_alt = models.CharField(max_length=200, blank=True)

    badge_number = models.CharField(max_length=20, blank=True, default="2009")
    badge_text = models.CharField(max_length=100, blank=True, default="Founded")

    class Meta:
        verbose_name = "Sample Homepage — About Section"
        verbose_name_plural = "Sample Homepage — About Section"

    def __str__(self) -> str:
        return "Sample Homepage — About Section"


class SampleServiceSection(models.Model):
    """Singleton — heading + CTA strip for the Services section."""

    subtitle = models.CharField(max_length=200, default="Our Services")
    title = models.CharField(max_length=300, default="Our Services")
    subheading = models.TextField(
        blank=True,
        help_text="Subheading shown under the section title",
    )
    cta_text = models.CharField(
        max_length=300, blank=True, default="",
        help_text="Section CTA tagline, e.g., 'Discover the right solution for your firm'",
    )
    cta_email = models.EmailField(blank=True, default="", help_text="Section CTA email link")

    class Meta:
        verbose_name = "Sample Homepage — Services Section Header"
        verbose_name_plural = "Sample Homepage — Services Section Header"

    def __str__(self) -> str:
        return "Sample Homepage — Services Section Header"


class SampleService(models.Model):
    """Service cards rendered on the sample homepage UI."""

    ICON_CHOICES = [
        ("fas fa-clipboard-check", "Clipboard Check (Audit)"),
        ("fas fa-calculator", "Calculator (Accounting)"),
        ("fas fa-dollar-sign", "Dollar Sign (Tax)"),
        ("fas fa-shield-alt", "Shield (Cybersecurity)"),
        ("fas fa-cogs", "Cogs (Software)"),
        ("fas fa-lightbulb", "Lightbulb (Consulting)"),
        ("fas fa-users-cog", "Users Cog (Virtual Services)"),
        ("fas fa-chart-line", "Chart Line"),
        ("fas fa-balance-scale", "Balance Scale"),
        ("fas fa-handshake", "Handshake"),
        ("fas fa-laptop-code", "Laptop Code"),
        ("fas fa-file-invoice-dollar", "File Invoice"),
    ]

    icon = models.CharField(max_length=50, choices=ICON_CHOICES, default="fas fa-clipboard-check")
    title = models.CharField(max_length=200)
    tagline = models.CharField(
        max_length=300, blank=True, default="",
        help_text="Short bold tagline shown above the description",
    )
    description = models.TextField()
    details = models.TextField(
        blank=True, default="",
        help_text="Bulleted detail list — put one item per line (will render as <ul>)",
    )
    link = models.CharField(max_length=200, default="#", help_text="Read More link URL")

    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Sample Homepage — Service"
        verbose_name_plural = "Sample Homepage — Services"

    def __str__(self) -> str:
        return self.title

    @property
    def details_list(self) -> list[str]:
        """Return the details textarea as a clean list of items."""
        return [line.strip() for line in (self.details or "").splitlines() if line.strip()]


class SampleWhyChooseSection(models.Model):
    """Singleton — Why Choose Us section."""

    subtitle = models.CharField(max_length=200, default="Why Choose Us")
    title = models.CharField(max_length=300, default="Why Harshwal & Company LLP?")
    description = models.TextField(blank=True, default="")

    point1_title = models.CharField(max_length=200, blank=True, default="")
    point1_text = models.CharField(max_length=500, blank=True, default="")
    point2_title = models.CharField(max_length=200, blank=True, default="")
    point2_text = models.CharField(max_length=500, blank=True, default="")
    point3_title = models.CharField(max_length=200, blank=True, default="")
    point3_text = models.CharField(max_length=500, blank=True, default="")
    point4_title = models.CharField(max_length=200, blank=True, default="")
    point4_text = models.CharField(max_length=500, blank=True, default="")

    cta_text = models.CharField(
        max_length=400, blank=True, default="",
        help_text="Section CTA tagline (e.g., \"Let's talk about how to make your accounting work better.\")",
    )
    cta_email = models.EmailField(blank=True, default="")
    button_text = models.CharField(max_length=100, blank=True, default="")
    button_link = models.CharField(max_length=200, blank=True, default="")

    class Meta:
        verbose_name = "Sample Homepage — Why Choose Us"
        verbose_name_plural = "Sample Homepage — Why Choose Us"

    def __str__(self) -> str:
        return "Sample Homepage — Why Choose Us"


class SampleBlogSection(models.Model):
    """Singleton — Blog / Insights section header + CTA."""

    subtitle = models.CharField(max_length=200, default="Insights & Best Practices")
    title = models.CharField(max_length=300, default="Insights & Best Practices")
    description = models.TextField(blank=True, default="")
    cta_text = models.CharField(max_length=300, blank=True, default="")
    button_text = models.CharField(max_length=100, blank=True, default="Contact Us")
    button_link = models.CharField(max_length=200, blank=True, default="/contact/")

    class Meta:
        verbose_name = "Sample Homepage — Blog Section Header"
        verbose_name_plural = "Sample Homepage — Blog Section Header"

    def __str__(self) -> str:
        return "Sample Homepage — Blog Section Header"


class SampleBlogPost(models.Model):
    """Blog cards shown on the sample homepage UI."""

    CATEGORY_CHOICES = [
        ("accounting", "Accounting"),
        ("audit", "Audit"),
        ("tax", "Tax"),
        ("technology", "Technology"),
        ("cybersecurity", "Cybersecurity"),
        ("consulting", "Consulting"),
        ("government", "Government"),
        ("news", "News"),
    ]

    title = models.CharField(max_length=300)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="accounting")
    author = models.CharField(max_length=200, blank=True, default="Harshwal & Company LLP")
    description = models.TextField(blank=True, default="")
    link = models.CharField(max_length=300, blank=True, default="")
    image = models.ImageField(upload_to="sample_homepage/blogs/", blank=True, null=True)
    image_alt = models.CharField(max_length=200, blank=True, default="")

    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Sample Homepage — Blog Post"
        verbose_name_plural = "Sample Homepage — Blog Posts"

    def __str__(self) -> str:
        return self.title

    def get_category_display_label(self) -> str:
        return dict(self.CATEGORY_CHOICES).get(self.category, self.category.title())


class SampleCTASection(models.Model):
    """Singleton — final call-to-action band on the sample homepage UI."""

    heading = models.CharField(
        max_length=400,
        default="Ready to Elevate Your Accounting Operations? Your Ability to Strategically Manage?",
    )
    subheading = models.TextField(
        blank=True, default="",
        help_text="Subheading text shown under the main heading",
    )
    button1_text = models.CharField(max_length=100, default="Schedule a Consultation")
    button1_link = models.CharField(max_length=200, default="/contact/?form=rfp")
    button2_text = models.CharField(max_length=100, default="Contact Us Today")
    button2_link = models.CharField(max_length=200, default="mailto:info@harshwal.com")

    class Meta:
        verbose_name = "Sample Homepage — Final CTA"
        verbose_name_plural = "Sample Homepage — Final CTA"

    def __str__(self) -> str:
        return "Sample Homepage — Final CTA"


class SampleSiteSetting(models.Model):
    """Singleton — site-level settings used by the sample homepage UI (e.g., footer year)."""

    footer_year = models.CharField(max_length=10, default=_current_year)

    class Meta:
        verbose_name = "Sample Homepage — Site Setting"
        verbose_name_plural = "Sample Homepage — Site Settings"

    def __str__(self) -> str:
        return "Sample Homepage — Site Setting"





























































































































