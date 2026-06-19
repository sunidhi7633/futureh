from django.contrib import admin
from django.utils.html import format_html
from .models import (
    SiteSetting,
    Stat,
    AboutSection,
    ServiceSection,
    Service,
    ServicePage,
    HeroSlide,
    GenericServicePage,
    WhyChooseSection,
    # TestimonialSection,
    RFPSubmission,
    # Financial Audit Page Models
    FinancialAuditPage,
    FinancialAuditServiceCard,
    FinancialAuditWhyChoosePoint,
    FinancialAuditProcessStep,
    FinancialAuditValuePoint,
    FinancialAuditFAQ,
    # Employee Benefit Plan Audit Page Models
    EmployeeBenefitPlanAuditPage,
    PlanType,
    Solution,
    WhyChoosePoint,
    PricingCard,
    IndirectCostAutomationPage,
    ICAFeature,
    InformationTechnologyPage,
    ITBenefit,
    ITExpertiseApp,
    ITSoftwareProduct,
    ITConsultingService,
    ITSecurityAuditPage,
    ITSecurityService,
    ITSecurityWhyChoose,
    SageIntacctPage,
    SecurityPage,
    SecurityBenefit,
    SecurityFocusPoint,
    SecurityAuditProcess,
    SecurityDeliverable,
    SecurityTool,
    SylogistPage,
    SylogistModule,
    AboutUsPage,
    AboutValue,
    AboutClientType,
    AboutAdvantage,
    TaxPreparationPage,
    TaxServiceItem,
    VirtualAuditPage,
    VirtualAuditBenefit,
    VirtualAuditServiceType,
    VirtualBookkeepingPage,
    BookkeepingAdvantage,
    VirtualBusinessManagerPage,
    BusinessManagerBenefit,
    VirtualCFOPage,
    VirtualCFOService,
    VirtualFinancialControllerPage,
    FinancialControllerService,
    AccountingConsultingPage,
    ConsultingReason,
    CyberSecurityPage,
    CyberSecurityService,
    CyberSecurityReason,
    News,
    NewsPageSettings,
    # Analytics
    VisitorSession,
    VisitorLog,
    ClickLog,
    # BaseAdditionalServicePage subclasses
    AccountingPoliciesPage,
    AccountingSoftwareImplementationPage,
    AccountsPayableReceivablePage,
    AuditPreparationPage,
    BusinessPersonalTaxPage,
    CasinoAuditPage,
    CloudSecurityPage,
    DisasterRecoveryPage,
    EncryptionPage,
    FinancialAccountingPage,
    FTRServicePage,
    GeneralLedgerReconstructionPage,
    GovernmentAuditPage,
    HRConsultingPage,
    IncomeTaxPage,
    InformationSystemAuditPage,
    InternalAuditPage,
    InternationalTaxPage,
    NetworkDefenseAuditPage,
    NotForProfitTax990Page,
    OutsourcedAccountingPage,
    OutsourcedAuditSupportPage,
    OutsourcedBookkeepingPage,
    OutsourcedTaxPreparationPage,
    PayrollServicesPage,
    PenetrationTestingPage,
    StateLocalTaxPage,
    TaxAccountingReportingStrategiesPage,
    TaxPlanningPage,
    UserEducationPage,
    WebVulnerabilitiesPage,
)


admin.site.site_header = "HCLLP Admin Portal"
admin.site.site_title = "HCLLP Admin Portal"
admin.site.index_title = "Welcome to HCLLP Admin Portal"


# ==========================================
# EXISTING ADMIN CONFIGURATIONS
# ==========================================

@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'footer_year')
    
    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


@admin.register(Stat)
class StatAdmin(admin.ModelAdmin):
    list_display = ('number', 'label', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    ordering = ('order',)


@admin.register(AboutSection)
class AboutSectionAdmin(admin.ModelAdmin):
    list_display = ('title',)
    
    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


@admin.register(ServiceSection)
class ServiceSectionAdmin(admin.ModelAdmin):
    list_display = ('subtitle', 'title')
    
    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    ordering = ('order',)


@admin.register(ServicePage)
class ServicePageAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order', 'is_active', 'preview_link')
    list_editable = ('order', 'is_active')
    search_fields = ('name', 'slug', 'hero_title')
    readonly_fields = ('created_at', 'updated_at')
    prepopulated_fields = {'slug': ('name',)}

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'icon', 'order', 'is_active')
        }),
        ('Hero Section', {
            'fields': (
                'hero_option',
                'hero_tagline',
                'hero_title',
                'hero_subtitle',
                'hero_button_text',
                'hero_button_link',
                'hero_background_image',
            )
        }),
        ('Content Blocks (Rich Text)', {
            'fields': ('content_block_1', 'content_block_2', 'content_block_3')
        }),
        ('Features', {
            'fields': ('features_title', 'features'),
            'description': 'JSON array expected: ["Feature 1", "Feature 2"]',
        }),
        ('Benefits', {
            'fields': ('benefits_title', 'benefits'),
            'description': 'JSON array expected: ["Benefit 1", "Benefit 2"]',
        }),
        ('Process Steps', {
            'fields': ('process_title', 'process_steps'),
            'description': 'JSON array expected: [{"title":"Step 1","description":"..."}]',
        }),
        ('Why Choose Us', {
            'fields': ('why_choose_title', 'why_choose_points'),
            'description': 'JSON array expected: ["Point 1", "Point 2"]',
        }),
        ('FAQ Section', {
            'fields': ('faq_title', 'faqs'),
            'description': 'JSON array expected: [{"question":"Q?","answer":"A"}]',
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    def preview_link(self, obj):
        return format_html('<a href="/services/{}/" target="_blank">View Page</a>', obj.slug)
    preview_link.short_description = 'Preview'


@admin.register(HeroSlide)
class HeroSlideAdmin(admin.ModelAdmin):
    list_display = ("title", "slide_type", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("slide_type", "is_active")
    search_fields = ("title", "subtitle", "description")


@admin.register(GenericServicePage)
class GenericServicePageAdmin(admin.ModelAdmin):
    list_display = ("service_name", "category", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("service_name", "slug")
    prepopulated_fields = {"slug": ("service_name",)}


@admin.register(WhyChooseSection)
class WhyChooseSectionAdmin(admin.ModelAdmin):
    list_display = ('title',)
    
    fieldsets = (
        ('Header', {
            'fields': ('subtitle', 'title', 'description')
        }),
        ('Image', {
            'fields': ('image',)
        }),
        ('Point 1', {
            'fields': ('point1_title', 'point1_text')
        }),
        ('Point 2', {
            'fields': ('point2_title', 'point2_text')
        }),
        ('Point 3', {
            'fields': ('point3_title', 'point3_text')
        }),
        ('Point 4', {
            'fields': ('point4_title', 'point4_text')
        }),
        ('Button', {
            'fields': ('button_text', 'button_link')
        }),
    )
    
    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# @admin.register(TestimonialSection)
# class TestimonialSectionAdmin(admin.ModelAdmin):
#     list_display = ('subtitle', 'title')
    
#     def has_add_permission(self, request):
#         if self.model.objects.count() >= 1:
#             return False
#         return True


@admin.register(RFPSubmission)
class RFPSubmissionAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'company', 'email', 'phone', 'status', 'submitted_at')
    list_filter = ('status', 'submitted_at')
    search_fields = ('first_name', 'last_name', 'company', 'email')
    list_editable = ('status',)
    readonly_fields = ('submitted_at', 'updated_at')
    ordering = ('-submitted_at',)
    
    fieldsets = (
        ('Contact Information', {
            'fields': ('first_name', 'last_name', 'job_title', 'company', 'email', 'phone', 'address')
        }),
        ('RFP Details', {
            'fields': ('attachment', 'comments', 'agreed_to_terms')
        }),
        ('Admin', {
            'fields': ('status', 'admin_notes', 'submitted_at', 'updated_at')
        }),
    )
    
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    full_name.short_description = 'Name'


# ==========================================
# FINANCIAL AUDIT PAGE - INLINE ADMINS
# ==========================================

class FinancialAuditServiceCardInline(admin.TabularInline):
    model = FinancialAuditServiceCard
    extra = 0
    fields = ('icon', 'title', 'description', 'order', 'is_active')
    ordering = ('order',)


class FinancialAuditWhyChoosePointInline(admin.TabularInline):
    model = FinancialAuditWhyChoosePoint
    extra = 0
    fields = ('icon', 'title', 'description', 'order', 'is_active')
    ordering = ('order',)


class FinancialAuditProcessStepInline(admin.TabularInline):
    model = FinancialAuditProcessStep
    extra = 0
    fields = ('step_number', 'title', 'description', 'order', 'is_active')
    ordering = ('order',)


class FinancialAuditValuePointInline(admin.TabularInline):
    model = FinancialAuditValuePoint
    extra = 0
    fields = ('text', 'order', 'is_active')
    ordering = ('order',)


class FinancialAuditFAQInline(admin.StackedInline):
    model = FinancialAuditFAQ
    extra = 0
    fields = ('question', 'answer', 'order', 'is_active')
    ordering = ('order',)


# ==========================================
# FINANCIAL AUDIT PAGE - MAIN ADMIN
# ==========================================

@admin.register(FinancialAuditPage)
class FinancialAuditPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)
    
    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': (
                'hero_subtitle',
                'hero_title',
                'hero_tagline',
                'hero_description',
                'hero_image',
                'hero_button_text',
                'hero_button_link'
            ),
            'classes': ('collapse',)
        }),
        ('Overview Section', {
            'fields': (
                'overview_subtitle',
                'overview_title',
                'overview_paragraph1',
                'overview_paragraph2',
                'overview_image'
            ),
            'classes': ('collapse',)
        }),
        ('Services Section Header', {
            'fields': (
                'services_subtitle',
                'services_title',
                'services_tagline'
            ),
            'description': 'Service cards can be added below in the "Service Cards" section.',
            'classes': ('collapse',)
        }),
        ('Why Choose Us Section Header', {
            'fields': (
                'why_choose_subtitle',
                'why_choose_title',
                'why_choose_tagline',
                'why_choose_image'
            ),
            'description': 'Why Choose points can be added below in the "Why Choose Points" section.',
            'classes': ('collapse',)
        }),
        ('Process Section Header', {
            'fields': (
                'process_subtitle',
                'process_title',
                'process_tagline'
            ),
            'description': 'Process steps can be added below in the "Process Steps" section.',
            'classes': ('collapse',)
        }),
        ('Value Section Header', {
            'fields': (
                'value_subtitle',
                'value_title',
                'value_intro_text',
                'value_image'
            ),
            'description': 'Value points can be added below in the "Value Points" section.',
            'classes': ('collapse',)
        }),
        ('FAQ Section Header', {
            'fields': (
                'faq_subtitle',
                'faq_title'
            ),
            'description': 'FAQ items can be added below in the "FAQs" section.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': (
                'cta_title',
                'cta_description',
                'cta_button1_text',
                'cta_button1_link',
                'cta_button2_text',
                'cta_button2_link'
            ),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [
        FinancialAuditServiceCardInline,
        FinancialAuditWhyChoosePointInline,
        FinancialAuditProcessStepInline,
        FinancialAuditValuePointInline,
        FinancialAuditFAQInline,
    ]
    
    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# EMPLOYEE BENEFIT PLAN AUDIT - INLINE ADMINS
# ==========================================

class PlanTypeInline(admin.TabularInline):
    model = PlanType
    extra = 0
    fields = ('title', 'order')
    ordering = ('order',)


class SolutionInline(admin.TabularInline):
    model = Solution
    extra = 0
    fields = ('description', 'order')
    ordering = ('order',)


class EBPAWhyChoosePointInline(admin.TabularInline):
    model = WhyChoosePoint
    extra = 0
    fields = ('text', 'order')
    ordering = ('order',)


class PricingCardInline(admin.TabularInline):
    model = PricingCard
    extra = 0
    fields = ('title', 'description', 'order')
    ordering = ('order',)


# ==========================================
# EMPLOYEE BENEFIT PLAN AUDIT - MAIN ADMIN
# ==========================================

@admin.register(EmployeeBenefitPlanAuditPage)
class EmployeeBenefitPlanAuditPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_subtitle', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('About Section', {
            'fields': ('about_label', 'about_title', 'about_description', 'about_image'),
            'classes': ('collapse',)
        }),
        ('Plan Types Section', {
            'fields': ('plan_types_heading',),
            'description': 'Individual plan types are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('AICPA Section', {
            'fields': ('aicpa_title', 'aicpa_paragraph1', 'aicpa_paragraph2', 'aicpa_paragraph3', 'aicpa_image'),
            'classes': ('collapse',)
        }),
        ('Solutions Section', {
            'fields': ('solutions_title', 'solutions_tagline'),
            'description': 'Individual solutions are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Why Choose Section', {
            'fields': ('why_choose_title', 'why_choose_paragraph1', 'why_choose_paragraph2', 'why_choose_paragraph3', 'why_choose_image'),
            'description': 'Checklist points are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Pricing Section', {
            'fields': ('pricing_title', 'pricing_note'),
            'description': 'Individual pricing cards are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [PlanTypeInline, SolutionInline, EBPAWhyChoosePointInline, PricingCardInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True

# ==========================================
# INDIRECT COST AUTOMATION - INLINE ADMINS
# ==========================================

class ICAFeatureInline(admin.TabularInline):
    model = ICAFeature
    extra = 0
    fields = ('title', 'description', 'order')
    ordering = ('order',)


# ==========================================
# INDIRECT COST AUTOMATION - MAIN ADMIN
# ==========================================

@admin.register(IndirectCostAutomationPage)
class IndirectCostAutomationPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_subtitle', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Introduction', {
            'fields': (
                'intro_label', 
                'intro_title', 
                'intro_paragraph1', 
                'intro_paragraph2', 
                'intro_paragraph3', 
                'intro_paragraph4', 
                'intro_paragraph5', 
                'intro_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: Technology Strategies', {
            'fields': (
                'strategies_label', 
                'strategies_title', 
                'strategies_paragraph1', 
                'strategies_paragraph2', 
                'strategies_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 3: Features', {
            'fields': ('features_label', 'features_title', 'features_note'),
            'description': 'Feature cards are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [ICAFeatureInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# INFORMATION TECHNOLOGY - INLINE ADMINS
# ==========================================

class ITBenefitInline(admin.TabularInline):
    model = ITBenefit
    extra = 0
    fields = ('text', 'order')
    ordering = ('order',)


class ITExpertiseAppInline(admin.TabularInline):
    model = ITExpertiseApp
    extra = 0
    fields = ('name', 'order')
    ordering = ('order',)


class ITSoftwareProductInline(admin.TabularInline):
    model = ITSoftwareProduct
    extra = 0
    fields = ('name', 'order')
    ordering = ('order',)


class ITConsultingServiceInline(admin.TabularInline):
    model = ITConsultingService
    extra = 0
    fields = ('name', 'order')
    ordering = ('order',)


# ==========================================
# INFORMATION TECHNOLOGY - MAIN ADMIN
# ==========================================

@admin.register(InformationTechnologyPage)
class InformationTechnologyPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_subtitle', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Accounting & Finance IT Services', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_image'
            ),
            'description': 'Benefit points are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 2: Right Accounting IT Architectures', {
            'fields': (
                'screen2_label',
                'screen2_title',
                'screen2_paragraph1',
                'screen2_paragraph2',
                'screen2_paragraph3',
                'screen2_paragraph4',
                'screen2_paragraph5',
                'screen2_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 3: IT Services Expert Support', {
            'fields': (
                'screen3_label',
                'screen3_title',
                'screen3_paragraph'
            ),
            'description': 'Applications list is managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 4: Accounting & Management Software', {
            'fields': (
                'screen4_label',
                'screen4_title'
            ),
            'description': 'Software products are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 5: Technology Consulting Covers', {
            'fields': (
                'screen5_label',
                'screen5_title',
                'screen5_note'
            ),
            'description': 'Consulting services are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [ITBenefitInline, ITExpertiseAppInline, ITSoftwareProductInline, ITConsultingServiceInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True

# ==========================================
# IT SECURITY AUDIT - INLINE ADMINS
# ==========================================

class ITSecurityServiceInline(admin.TabularInline):
    model = ITSecurityService
    extra = 0
    fields = ('name', 'order')
    ordering = ('order',)


class ITSecurityWhyChooseInline(admin.TabularInline):
    model = ITSecurityWhyChoose
    extra = 0
    fields = ('title', 'description', 'order')
    ordering = ('order',)


# ==========================================
# IT SECURITY AUDIT - MAIN ADMIN
# ==========================================

@admin.register(ITSecurityAuditPage)
class ITSecurityAuditPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_subtitle', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: IT Security Audit Intro', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_paragraph3',
                'screen1_paragraph4',
                'screen1_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: Services We Provide', {
            'fields': (
                'screen2_label',
                'screen2_title'
            ),
            'description': 'Services are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 3: Why Choose Us', {
            'fields': (
                'screen3_label',
                'screen3_title'
            ),
            'description': 'Why choose points are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 4: CTA Section', {
            'fields': ('screen4_title', 'screen4_paragraph', 'screen4_button_text', 'screen4_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [ITSecurityServiceInline, ITSecurityWhyChooseInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# SAGE INTACCT - MAIN ADMIN
# ==========================================

@admin.register(SageIntacctPage)
class SageIntacctPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_subtitle', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Introduction', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: Sage Integration Services', {
            'fields': (
                'screen2_label',
                'screen2_title',
                'screen2_paragraph1',
                'screen2_paragraph2',
                'screen2_paragraph3',
                'screen2_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 3: Sage Training & Support', {
            'fields': (
                'screen3_label',
                'screen3_title',
                'screen3_paragraph1',
                'screen3_paragraph2',
                'screen3_image'
            ),
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# SECURITY PAGE - INLINE ADMINS
# ==========================================

class SecurityBenefitInline(admin.TabularInline):
    model = SecurityBenefit
    extra = 1
    fields = ('text', 'order')
    ordering = ('order',)


class SecurityFocusPointInline(admin.TabularInline):
    model = SecurityFocusPoint
    extra = 1
    fields = ('text', 'order')
    ordering = ('order',)


class SecurityAuditProcessInline(admin.TabularInline):
    model = SecurityAuditProcess
    extra = 1
    fields = ('title', 'description', 'order')
    ordering = ('order',)


class SecurityDeliverableInline(admin.TabularInline):
    model = SecurityDeliverable
    extra = 1
    fields = ('text', 'order')
    ordering = ('order',)


class SecurityToolInline(admin.TabularInline):
    model = SecurityTool
    extra = 1
    fields = ('name', 'order')
    ordering = ('order',)


# ==========================================
# SECURITY PAGE - MAIN ADMIN
# ==========================================

@admin.register(SecurityPage)
class SecurityPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Introduction', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_benefits_title',
                'screen1_image'
            ),
            'description': 'Benefits are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 2: Our Primary Goal', {
            'fields': (
                'screen2_label',
                'screen2_title',
                'screen2_paragraph',
                'screen2_focus_title',
                'screen2_objective',
                'screen2_image'
            ),
            'description': 'Focus points are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 3: IT Audit Process', {
            'fields': (
                'screen3_label',
                'screen3_title'
            ),
            'description': 'Audit process items are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 4: Deliverables & Tools', {
            'fields': (
                'screen4_label',
                'screen4_deliverables_title',
                'screen4_tools_title',
                'screen4_tools_link_text',
                'screen4_tools_link_url'
            ),
            'description': 'Deliverables and tools are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [
        SecurityBenefitInline,
        SecurityFocusPointInline,
        SecurityAuditProcessInline,
        SecurityDeliverableInline,
        SecurityToolInline,
    ]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# SYLOGIST PAGE - INLINE ADMINS
# ==========================================

class SylogistModuleInline(admin.TabularInline):
    model = SylogistModule
    extra = 1
    fields = ('name', 'order')
    ordering = ('order',)


# ==========================================
# SYLOGIST PAGE - MAIN ADMIN
# ==========================================

@admin.register(SylogistPage)
class SylogistPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Sylogist Implementation', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_paragraph3',
                'screen1_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: Empowering Missions', {
            'fields': (
                'screen2_label',
                'screen2_title',
                'screen2_paragraph1',
                'screen2_paragraph2',
                'screen2_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 3: Microsoft Dynamics 365', {
            'fields': (
                'screen3_label',
                'screen3_title',
                'screen3_paragraph',
                'screen3_image'
            ),
            'description': 'Modules are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [SylogistModuleInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# ABOUT US PAGE - INLINE ADMINS
# ==========================================

class AboutValueInline(admin.TabularInline):
    model = AboutValue
    extra = 1
    fields = ('title', 'description', 'order')
    ordering = ('order',)


class AboutClientTypeInline(admin.TabularInline):
    model = AboutClientType
    extra = 1
    fields = ('title', 'description', 'order')
    ordering = ('order',)


class AboutAdvantageInline(admin.TabularInline):
    model = AboutAdvantage
    extra = 1
    fields = ('title', 'description', 'order')
    ordering = ('order',)


# ==========================================
# ABOUT US PAGE - MAIN ADMIN
# ==========================================

@admin.register(AboutUsPage)
class AboutUsPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_tagline', 'hero_title', 'hero_subtitle', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Our Story', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_paragraph3',
                'screen1_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: Our Mission & Values', {
            'fields': (
                'screen2_label',
                'screen2_title',
                'screen2_subtitle',
                'screen2_image'
            ),
            'description': 'Values are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 3: Who We Serve', {
            'fields': (
                'screen3_label',
                'screen3_title',
                'screen3_subtitle'
            ),
            'description': 'Client types are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 4: The Leadership', {
            'fields': (
                'screen4_label',
                'screen4_title',
                'screen4_leader_name',
                'screen4_leader_role',
                'screen4_paragraph1',
                'screen4_paragraph2',
                'screen4_leader_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 5: Why Choose Us', {
            'fields': (
                'screen5_label',
                'screen5_title',
                'screen5_subtitle'
            ),
            'description': 'Advantages are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link', 'cta_button2_text', 'cta_button2_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'seo_meta_description', 'seo_keywords'),
            'classes': ('collapse',)
        }),
    )

    inlines = [
        AboutValueInline,
        AboutClientTypeInline,
        AboutAdvantageInline,
    ]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# TAX PREPARATION - INLINE ADMINS
# ==========================================

class TaxServiceItemInline(admin.TabularInline):
    model = TaxServiceItem
    extra = 1
    fields = ('name', 'order')
    ordering = ('order',)


# ==========================================
# TAX PREPARATION - MAIN ADMIN
# ==========================================

@admin.register(TaxPreparationPage)
class TaxPreparationPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Introduction', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_paragraph3',
                'screen1_paragraph4',
                'screen1_paragraph5',
                'screen1_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: Tax Filing Services', {
            'fields': (
                'screen2_label',
                'screen2_title',
                'screen2_paragraph1',
                'screen2_paragraph2',
                'screen2_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 3: Our Tax Services', {
            'fields': (
                'screen3_label',
                'screen3_title'
            ),
            'description': 'Tax service items are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 4: Value of Tax Preparation', {
            'fields': (
                'screen4_label',
                'screen4_title',
                'screen4_paragraph',
                'screen4_image'
            ),
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [TaxServiceItemInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# VIRTUAL AUDIT - INLINE ADMINS
# ==========================================

class VirtualAuditBenefitInline(admin.TabularInline):
    model = VirtualAuditBenefit
    extra = 1
    fields = ('text', 'order')
    ordering = ('order',)


class VirtualAuditServiceTypeInline(admin.TabularInline):
    model = VirtualAuditServiceType
    extra = 1
    fields = ('name', 'order')
    ordering = ('order',)


# ==========================================
# VIRTUAL AUDIT - MAIN ADMIN
# ==========================================

@admin.register(VirtualAuditPage)
class VirtualAuditPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Introduction & Benefits', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_benefits_title',
                'screen1_image'
            ),
            'description': 'Benefits are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 2: Technology & Services', {
            'fields': (
                'screen2_label',
                'screen2_paragraph',
                'screen2_services_title',
                'screen2_image'
            ),
            'description': 'Service types are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [
        VirtualAuditBenefitInline,
        VirtualAuditServiceTypeInline,
    ]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# VIRTUAL BOOKKEEPING - INLINE ADMINS
# ==========================================

class BookkeepingAdvantageInline(admin.TabularInline):
    model = BookkeepingAdvantage
    extra = 1
    fields = ('text', 'order')
    ordering = ('order',)


# ==========================================
# VIRTUAL BOOKKEEPING - MAIN ADMIN
# ==========================================

@admin.register(VirtualBookkeepingPage)
class VirtualBookkeepingPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Introduction', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_paragraph3',
                'screen1_paragraph4',
                'screen1_paragraph5',
                'screen1_paragraph6',
                'screen1_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: Advantages', {
            'fields': (
                'screen2_label',
                'screen2_title'
            ),
            'description': 'Advantages are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [BookkeepingAdvantageInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# VIRTUAL BUSINESS MANAGER - INLINE ADMINS
# ==========================================

class BusinessManagerBenefitInline(admin.TabularInline):
    model = BusinessManagerBenefit
    extra = 1
    fields = ('text', 'order')
    ordering = ('order',)


# ==========================================
# VIRTUAL BUSINESS MANAGER - MAIN ADMIN
# ==========================================

@admin.register(VirtualBusinessManagerPage)
class VirtualBusinessManagerPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Introduction', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: About Harshwal', {
            'fields': (
                'screen2_label',
                'screen2_paragraph1',
                'screen2_paragraph2',
                'screen2_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 3: Benefits', {
            'fields': (
                'screen3_label',
                'screen3_title'
            ),
            'description': 'Benefits are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [BusinessManagerBenefitInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True

# Add these to your existing admin.py

# Add to imports:
# from .models import VirtualCFOPage, VirtualCFOService

# ==========================================
# VIRTUAL CFO - INLINE ADMINS
# ==========================================

class VirtualCFOServiceInline(admin.TabularInline):
    model = VirtualCFOService
    extra = 1
    fields = ('text', 'order')
    ordering = ('order',)


# ==========================================
# VIRTUAL CFO - MAIN ADMIN
# ==========================================

@admin.register(VirtualCFOPage)
class VirtualCFOPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_tagline', 'hero_title', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Introduction', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_paragraph3',
                'screen1_paragraph4',
                'screen1_paragraph5',
                'screen1_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: Pricing', {
            'fields': (
                'screen2_label',
                'screen2_title',
                'screen2_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 3: Services', {
            'fields': (
                'screen3_label',
                'screen3_title',
                'screen3_paragraph',
                'screen3_services_title'
            ),
            'description': 'Services are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [VirtualCFOServiceInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# VIRTUAL FINANCIAL CONTROLLER - INLINE ADMINS
# ==========================================

class FinancialControllerServiceInline(admin.TabularInline):
    model = FinancialControllerService
    extra = 1
    fields = ('name', 'order')
    ordering = ('order',)


# ==========================================
# VIRTUAL FINANCIAL CONTROLLER - MAIN ADMIN
# ==========================================

@admin.register(VirtualFinancialControllerPage)
class VirtualFinancialControllerPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_tagline', 'hero_title', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Introduction', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_paragraph3',
                'screen1_paragraph4',
                'screen1_paragraph5',
                'screen1_paragraph6',
                'screen1_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: Services', {
            'fields': (
                'screen2_label',
                'screen2_tagline',
                'screen2_title'
            ),
            'description': 'Services are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [FinancialControllerServiceInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ==========================================
# ACCOUNTING CONSULTING - INLINE ADMINS
# ==========================================

class ConsultingReasonInline(admin.TabularInline):
    model = ConsultingReason
    extra = 1
    fields = ('title', 'description', 'order')
    ordering = ('order',)


# ==========================================
# ACCOUNTING CONSULTING - MAIN ADMIN
# ==========================================

@admin.register(AccountingConsultingPage)
class AccountingConsultingPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_subtitle', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Introduction', {
            'fields': (
                'screen1_label',
                'screen1_tagline',
                'screen1_title',
                'screen1_paragraph',
                'screen1_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: Insights', {
            'fields': (
                'screen2_label',
                'screen2_title',
                'screen2_paragraph',
                'screen2_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 3: Reasons', {
            'fields': (
                'screen3_label',
                'screen3_tagline',
                'screen3_title'
            ),
            'description': 'Reasons are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 4: Standardization', {
            'fields': (
                'screen4_label',
                'screen4_tagline',
                'screen4_title',
                'screen4_paragraph1',
                'screen4_paragraph2',
                'screen4_image'
            ),
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [ConsultingReasonInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True

# ==========================================
# CYBER SECURITY - INLINE ADMINS
# ==========================================

class CyberSecurityServiceInline(admin.TabularInline):
    model = CyberSecurityService
    extra = 1
    fields = ('name', 'order')
    ordering = ('order',)


class CyberSecurityReasonInline(admin.TabularInline):
    model = CyberSecurityReason
    extra = 1
    fields = ('text', 'order')
    ordering = ('order',)


# ==========================================
# CYBER SECURITY - MAIN ADMIN
# ==========================================

@admin.register(CyberSecurityPage)
class CyberSecurityPageAdmin(admin.ModelAdmin):
    list_display = ('page_name', 'is_active', 'updated_at')
    readonly_fields = ('updated_at',)

    fieldsets = (
        ('Page Settings', {
            'fields': ('page_name', 'is_active', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Hero Section', {
            'fields': ('hero_breadcrumb', 'hero_title', 'hero_subtitle', 'hero_button_text', 'hero_button_link'),
            'classes': ('collapse',)
        }),
        ('Screen 1: Introduction', {
            'fields': (
                'screen1_label',
                'screen1_title',
                'screen1_paragraph1',
                'screen1_paragraph2',
                'screen1_paragraph3',
                'screen1_paragraph4',
                'screen1_paragraph5',
                'screen1_image'
            ),
            'classes': ('collapse',)
        }),
        ('Screen 2: Services', {
            'fields': (
                'screen2_label',
                'screen2_title'
            ),
            'description': 'Services are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('Screen 3: Why Choose Us', {
            'fields': (
                'screen3_label',
                'screen3_title'
            ),
            'description': 'Reasons are managed below as inline items.',
            'classes': ('collapse',)
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )

    inlines = [CyberSecurityServiceInline, CyberSecurityReasonInline]

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ─── Blog / Magazine Slider ────────────────────────────────────────────────────

from .models import BlogPost

@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'is_active', 'created_at', 'thumb')
    list_display_links = ('title',)
    list_editable = ('is_active',)
    list_filter = ('category', 'is_active')
    search_fields = ('title', 'author')
    ordering = ('-created_at',)

    def thumb(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:40px;width:60px;object-fit:cover;border-radius:6px;">',
                obj.image.url,
            )
        return '—'
    thumb.short_description = 'Preview'


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'order', 'is_active', 'created_at')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'date')
    search_fields = ('title', 'description', 'content')
    prepopulated_fields = {'slug': ('title',)}
    ordering = ('-date', 'order')
    readonly_fields = ('created_at',)


@admin.register(NewsPageSettings)
class NewsPageSettingsAdmin(admin.ModelAdmin):
    list_display = ('hero_title',)

    def has_add_permission(self, request):
        if self.model.objects.count() >= 1:
            return False
        return True


# ════════════════════════════════════════════════════════════════════════════
# SAMPLE HOMEPAGE UI ADMIN
# ════════════════════════════════════════════════════════════════════════════
from .models import (
    SampleHeroSlide,
    SampleStat,
    SampleAboutSection,
    SampleServiceSection,
    SampleService,
    SampleWhyChooseSection,
    SampleBlogSection,
    SampleBlogPost,
    SampleCTASection,
    SampleSiteSetting,
)


def _singleton_no_add(cls):
    """Helper that makes a ModelAdmin disallow adding more than one row."""
    def has_add_permission(self, request):
        return self.model.objects.count() < 1
    cls.has_add_permission = has_add_permission
    return cls


@admin.register(SampleHeroSlide)
class SampleHeroSlideAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("title", "category", "tagline")
    ordering = ("order", "id")


@admin.register(SampleStat)
class SampleStatAdmin(admin.ModelAdmin):
    list_display = ("number", "label", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)


@admin.register(SampleAboutSection)
@_singleton_no_add
class SampleAboutSectionAdmin(admin.ModelAdmin):
    list_display = ("title",)


@admin.register(SampleServiceSection)
@_singleton_no_add
class SampleServiceSectionAdmin(admin.ModelAdmin):
    list_display = ("title", "subtitle")


@admin.register(SampleService)
class SampleServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "tagline", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("title", "tagline")
    ordering = ("order", "id")


@admin.register(SampleWhyChooseSection)
@_singleton_no_add
class SampleWhyChooseSectionAdmin(admin.ModelAdmin):
    list_display = ("title", "subtitle")


@admin.register(SampleBlogSection)
@_singleton_no_add
class SampleBlogSectionAdmin(admin.ModelAdmin):
    list_display = ("title", "subtitle")


@admin.register(SampleBlogPost)
class SampleBlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "author", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("title", "author")
    ordering = ("order", "id")


@admin.register(SampleCTASection)
@_singleton_no_add
class SampleCTASectionAdmin(admin.ModelAdmin):
    list_display = ("heading",)


@admin.register(SampleSiteSetting)
@_singleton_no_add
class SampleSiteSettingAdmin(admin.ModelAdmin):
    list_display = ("footer_year",)


# ════════════════════════════════════════════════════════════════════════════
# ADDITIONAL SERVICE PAGES (BaseAdditionalServicePage subclasses)
# ════════════════════════════════════════════════════════════════════════════

class BaseAdditionalServicePageAdmin(admin.ModelAdmin):
    list_display = ('service_name', 'slug', 'category', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('service_name', 'slug', 'hero_title')
    prepopulated_fields = {'slug': ('service_name',)}
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Basic Information', {
            'fields': ('service_name', 'slug', 'category', 'icon', 'order', 'is_active'),
        }),
        ('Theme', {
            'fields': ('theme_accent_1', 'theme_accent_2', 'theme_tilt_intensity'),
            'classes': ('collapse',),
        }),
        ('Hero Section', {
            'fields': (
                'hero_option',
                'hero_tagline',
                'hero_title',
                'hero_subtitle',
                'hero_button_text',
                'hero_button_link',
                'hero_image',
                'hero_background_image',
            ),
            'classes': ('collapse',),
        }),
        ('Content Blocks', {
            'fields': ('content_block_1', 'content_block_2', 'content_block_3'),
            'classes': ('collapse',),
        }),
        ('Legacy Content', {
            'fields': ('main_content', 'why_choose_content', 'process_content'),
            'classes': ('collapse',),
        }),
        ('Features & Benefits', {
            'fields': ('features_title', 'features', 'benefits_title', 'benefits'),
            'description': 'JSON arrays: ["Item 1", "Item 2"]',
            'classes': ('collapse',),
        }),
        ('Process Steps', {
            'fields': ('process_title', 'process_steps'),
            'description': 'JSON array: [{"title": "Step 1", "description": "..."}]',
            'classes': ('collapse',),
        }),
        ('Why Choose Us', {
            'fields': ('why_choose_title', 'why_choose_points'),
            'description': 'JSON array: ["Point 1", "Point 2"]',
            'classes': ('collapse',),
        }),
        ('FAQ Section', {
            'fields': ('faq_title', 'faqs'),
            'description': 'JSON array: [{"question": "Q?", "answer": "A"}]',
            'classes': ('collapse',),
        }),
        ('CTA Section', {
            'fields': ('cta_title', 'cta_description', 'cta_button_text', 'cta_button_link'),
            'classes': ('collapse',),
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


_ADDITIONAL_SERVICE_PAGE_MODELS = [
    AccountingPoliciesPage,
    AccountingSoftwareImplementationPage,
    AccountsPayableReceivablePage,
    AuditPreparationPage,
    BusinessPersonalTaxPage,
    CasinoAuditPage,
    CloudSecurityPage,
    DisasterRecoveryPage,
    EncryptionPage,
    FinancialAccountingPage,
    FTRServicePage,
    GeneralLedgerReconstructionPage,
    GovernmentAuditPage,
    HRConsultingPage,
    IncomeTaxPage,
    InformationSystemAuditPage,
    InternalAuditPage,
    InternationalTaxPage,
    NetworkDefenseAuditPage,
    NotForProfitTax990Page,
    OutsourcedAccountingPage,
    OutsourcedAuditSupportPage,
    OutsourcedBookkeepingPage,
    OutsourcedTaxPreparationPage,
    PayrollServicesPage,
    PenetrationTestingPage,
    StateLocalTaxPage,
    TaxAccountingReportingStrategiesPage,
    TaxPlanningPage,
    UserEducationPage,
    WebVulnerabilitiesPage,
]

for _model in _ADDITIONAL_SERVICE_PAGE_MODELS:
    admin.site.register(_model, BaseAdditionalServicePageAdmin)


# ════════════════════════════════════════════════════════════════════════════
# ANALYTICS (read-only)
# ════════════════════════════════════════════════════════════════════════════

@admin.register(VisitorSession)
class VisitorSessionAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'country', 'city', 'device_type', 'browser', 'page_count', 'is_returning', 'converted', 'first_seen', 'last_seen')
    list_filter = ('device_type', 'is_returning', 'country')
    search_fields = ('ip_address', 'country', 'city', 'browser')
    readonly_fields = ('session_key', 'ip_address', 'country', 'city', 'device_type', 'browser', 'os', 'referrer', 'first_seen', 'last_seen', 'page_count', 'is_returning', 'contact')
    ordering = ('-last_seen',)

    def converted(self, obj):
        return obj.converted
    converted.boolean = True
    converted.short_description = 'Converted'

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(VisitorLog)
class VisitorLogAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'path', 'country', 'city', 'device_type', 'browser', 'method', 'timestamp')
    list_filter = ('device_type', 'method', 'country', 'is_returning')
    search_fields = ('ip_address', 'path', 'country', 'city')
    readonly_fields = ('ip_address', 'user_agent', 'os', 'browser', 'device_type', 'path', 'referrer', 'session_key', 'session', 'method', 'timestamp', 'country', 'city', 'full_location', 'is_returning')
    ordering = ('-timestamp',)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(ClickLog)
class ClickLogAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'path', 'element', 'text', 'href', 'timestamp')
    list_filter = ('element',)
    search_fields = ('ip_address', 'path', 'text', 'href')
    readonly_fields = ('ip_address', 'session_key', 'path', 'element', 'text', 'href', 'timestamp')
    ordering = ('-timestamp',)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False




































































































































































