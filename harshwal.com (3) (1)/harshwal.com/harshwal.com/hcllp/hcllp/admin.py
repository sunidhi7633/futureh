from django.contrib import admin
from django.urls import path
from admin_ui import views as admin_ui_views


class SecuredAdminSite(admin.AdminSite):
    """Custom admin site that uses 2FA OTP login instead of Django's default."""

    site_header = "HCLLP Admin Portal"
    site_title = "HCLLP Admin Portal"
    index_title = "Welcome to HCLLP Admin Portal"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("login/", admin_ui_views.admin_login, name="login"),
            path("otp/", admin_ui_views.admin_otp_verify, name="otp_verify"),
            path("logout/", admin_ui_views.admin_logout, name="logout"),
        ]
        return custom_urls + urls


# Create a single instance to replace admin.site
secured_admin_site = SecuredAdminSite(name="secured_admin")

# Import core admin classes to reuse configurations
from core import admin as core_admin
from chatbot import admin as chatbot_admin
from industries import admin as industries_admin
from django.contrib.auth.models import User, Group
from django.contrib.auth import admin as auth_admin

from core.models import (
    SiteSetting, Stat, AboutSection, ServiceSection, Service, ServicePage,
    HeroSlide, GenericServicePage, WhyChooseSection, RFPSubmission,
    FinancialAuditPage, EmployeeBenefitPlanAuditPage, IndirectCostAutomationPage,
    InformationTechnologyPage, ITSecurityAuditPage, SageIntacctPage, SecurityPage,
    SylogistPage, AboutUsPage, TaxPreparationPage, VirtualAuditPage,
    VirtualBookkeepingPage, VirtualBusinessManagerPage, VirtualCFOPage,
    VirtualFinancialControllerPage, AccountingConsultingPage, CyberSecurityPage,
    BlogPost, News, NewsPageSettings,
    VisitorSession, VisitorLog, ClickLog,
    AccountingPoliciesPage, AccountingSoftwareImplementationPage,
    AccountsPayableReceivablePage, AuditPreparationPage, BusinessPersonalTaxPage,
    CasinoAuditPage, CloudSecurityPage, DisasterRecoveryPage, EncryptionPage,
    FinancialAccountingPage, FTRServicePage, GeneralLedgerReconstructionPage,
    GovernmentAuditPage, HRConsultingPage, IncomeTaxPage, InformationSystemAuditPage,
    InternalAuditPage, InternationalTaxPage, NetworkDefenseAuditPage,
    NotForProfitTax990Page, OutsourcedAccountingPage, OutsourcedAuditSupportPage,
    OutsourcedBookkeepingPage, OutsourcedTaxPreparationPage, PayrollServicesPage,
    PenetrationTestingPage, StateLocalTaxPage, TaxAccountingReportingStrategiesPage,
    TaxPlanningPage, UserEducationPage, WebVulnerabilitiesPage,
)
from chatbot.models import ChatLead, ChatMessage, ChatSession
from industries.models import Industry, IndustryBlock, IndustryNewsItem, IndustryProduct, IndustryFAQ

# Register all models with the secured admin site using the same admin classes
secured_admin_site.register(SiteSetting, core_admin.SiteSettingAdmin)
secured_admin_site.register(Stat, core_admin.StatAdmin)
secured_admin_site.register(AboutSection, core_admin.AboutSectionAdmin)
secured_admin_site.register(ServiceSection, core_admin.ServiceSectionAdmin)
secured_admin_site.register(Service, core_admin.ServiceAdmin)
secured_admin_site.register(ServicePage, core_admin.ServicePageAdmin)
secured_admin_site.register(HeroSlide, core_admin.HeroSlideAdmin)
secured_admin_site.register(GenericServicePage, core_admin.GenericServicePageAdmin)
secured_admin_site.register(WhyChooseSection, core_admin.WhyChooseSectionAdmin)
secured_admin_site.register(RFPSubmission, core_admin.RFPSubmissionAdmin)
secured_admin_site.register(FinancialAuditPage, core_admin.FinancialAuditPageAdmin)
secured_admin_site.register(EmployeeBenefitPlanAuditPage, core_admin.EmployeeBenefitPlanAuditPageAdmin)
secured_admin_site.register(IndirectCostAutomationPage, core_admin.IndirectCostAutomationPageAdmin)
secured_admin_site.register(InformationTechnologyPage, core_admin.InformationTechnologyPageAdmin)
secured_admin_site.register(ITSecurityAuditPage, core_admin.ITSecurityAuditPageAdmin)
secured_admin_site.register(SageIntacctPage, core_admin.SageIntacctPageAdmin)
secured_admin_site.register(SecurityPage, core_admin.SecurityPageAdmin)
secured_admin_site.register(SylogistPage, core_admin.SylogistPageAdmin)
secured_admin_site.register(AboutUsPage, core_admin.AboutUsPageAdmin)
secured_admin_site.register(TaxPreparationPage, core_admin.TaxPreparationPageAdmin)
secured_admin_site.register(VirtualAuditPage, core_admin.VirtualAuditPageAdmin)
secured_admin_site.register(VirtualBookkeepingPage, core_admin.VirtualBookkeepingPageAdmin)
secured_admin_site.register(VirtualBusinessManagerPage, core_admin.VirtualBusinessManagerPageAdmin)
secured_admin_site.register(VirtualCFOPage, core_admin.VirtualCFOPageAdmin)
secured_admin_site.register(VirtualFinancialControllerPage, core_admin.VirtualFinancialControllerPageAdmin)
secured_admin_site.register(AccountingConsultingPage, core_admin.AccountingConsultingPageAdmin)
secured_admin_site.register(CyberSecurityPage, core_admin.CyberSecurityPageAdmin)
secured_admin_site.register(BlogPost, core_admin.BlogPostAdmin)
secured_admin_site.register(News, core_admin.NewsAdmin)
secured_admin_site.register(NewsPageSettings, core_admin.NewsPageSettingsAdmin)

# Analytics (read-only)
secured_admin_site.register(VisitorSession, core_admin.VisitorSessionAdmin)
secured_admin_site.register(VisitorLog, core_admin.VisitorLogAdmin)
secured_admin_site.register(ClickLog, core_admin.ClickLogAdmin)

# BaseAdditionalServicePage subclasses
_additional_service_pages = [
    AccountingPoliciesPage, AccountingSoftwareImplementationPage,
    AccountsPayableReceivablePage, AuditPreparationPage, BusinessPersonalTaxPage,
    CasinoAuditPage, CloudSecurityPage, DisasterRecoveryPage, EncryptionPage,
    FinancialAccountingPage, FTRServicePage, GeneralLedgerReconstructionPage,
    GovernmentAuditPage, HRConsultingPage, IncomeTaxPage, InformationSystemAuditPage,
    InternalAuditPage, InternationalTaxPage, NetworkDefenseAuditPage,
    NotForProfitTax990Page, OutsourcedAccountingPage, OutsourcedAuditSupportPage,
    OutsourcedBookkeepingPage, OutsourcedTaxPreparationPage, PayrollServicesPage,
    PenetrationTestingPage, StateLocalTaxPage, TaxAccountingReportingStrategiesPage,
    TaxPlanningPage, UserEducationPage, WebVulnerabilitiesPage,
]
for _model in _additional_service_pages:
    secured_admin_site.register(_model, core_admin.BaseAdditionalServicePageAdmin)

# Register authentication models
secured_admin_site.register(User, auth_admin.UserAdmin)
secured_admin_site.register(Group, auth_admin.GroupAdmin)

# Register chatbot models
secured_admin_site.register(ChatLead, chatbot_admin.ChatLeadAdmin)
secured_admin_site.register(ChatMessage, chatbot_admin.ChatMessageAdmin)
secured_admin_site.register(ChatSession, chatbot_admin.ChatSessionAdmin)

# Register industries models
secured_admin_site.register(Industry, industries_admin.IndustryAdmin)
secured_admin_site.register(IndustryBlock, industries_admin.IndustryBlockAdmin)
secured_admin_site.register(IndustryNewsItem, industries_admin.IndustryNewsItemAdmin)
secured_admin_site.register(IndustryProduct, industries_admin.IndustryProductAdmin)
secured_admin_site.register(IndustryFAQ, industries_admin.IndustryFAQAdmin)
