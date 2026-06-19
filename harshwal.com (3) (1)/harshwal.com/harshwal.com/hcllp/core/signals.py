from django.core.cache import cache
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

_SIDEBAR_CACHE_KEY = 'admin_sidebar_generic_services_v2'

_MODEL_CACHE_KEYS = {
    'SiteSetting': ['footer_year', 'site_settings', 'site_globals_v1'],
    'AboutSection': ['about_section', 'homepage_data'],
    'WhyChooseSection': ['why_choose_section', 'homepage_data'],
    'Service': ['services', 'homepage_data'],
    'ServiceSection': ['service_section', 'homepage_data'],
    'Stat': ['stats', 'homepage_data'],
    'FinancialAuditPage': ['financial_audit_page'],
    'EmployeeBenefitPlanAuditPage': ['employee_benefit_page'],
    'TaxPreparationPage': ['tax_prep_page'],
    'VirtualAuditPage': ['virtual_audit_page'],
    'ITSecurityAuditPage': ['it_security_page'],
    'AboutUsPage': ['about_us_page'],
    # Navbar / site globals cache (set in core.context_processors.site_globals)
    'ServicePage': ['navbar_service_pages', 'site_globals_v1'],
    # Admin sidebar cache (set in admin_ui.context_processors.admin_legacy_sidebar)
    'AccountingPoliciesPage': [_SIDEBAR_CACHE_KEY],
    'AccountingSoftwareImplementationPage': [_SIDEBAR_CACHE_KEY],
    'AccountsPayableReceivablePage': [_SIDEBAR_CACHE_KEY],
    'AuditPreparationPage': [_SIDEBAR_CACHE_KEY],
    'BusinessPersonalTaxPage': [_SIDEBAR_CACHE_KEY],
    'CasinoAuditPage': [_SIDEBAR_CACHE_KEY],
    'CloudSecurityPage': [_SIDEBAR_CACHE_KEY],
    'DisasterRecoveryPage': [_SIDEBAR_CACHE_KEY],
    'EncryptionPage': [_SIDEBAR_CACHE_KEY],
    'FinancialAccountingPage': [_SIDEBAR_CACHE_KEY],
    'FTRServicePage': [_SIDEBAR_CACHE_KEY],
    'GeneralLedgerReconstructionPage': [_SIDEBAR_CACHE_KEY],
    'GovernmentAuditPage': [_SIDEBAR_CACHE_KEY],
    'HRConsultingPage': [_SIDEBAR_CACHE_KEY],
    'IncomeTaxPage': [_SIDEBAR_CACHE_KEY],
    'InformationSystemAuditPage': [_SIDEBAR_CACHE_KEY],
    'InternalAuditPage': [_SIDEBAR_CACHE_KEY],
    'InternationalTaxPage': [_SIDEBAR_CACHE_KEY],
    'NetworkDefenseAuditPage': [_SIDEBAR_CACHE_KEY],
    'NotForProfitTax990Page': [_SIDEBAR_CACHE_KEY],
    'OutsourcedAccountingPage': [_SIDEBAR_CACHE_KEY],
    'OutsourcedAuditSupportPage': [_SIDEBAR_CACHE_KEY],
    'OutsourcedBookkeepingPage': [_SIDEBAR_CACHE_KEY],
    'OutsourcedTaxPreparationPage': [_SIDEBAR_CACHE_KEY],
    'PayrollServicesPage': [_SIDEBAR_CACHE_KEY],
    'PenetrationTestingPage': [_SIDEBAR_CACHE_KEY],
    'StateLocalTaxPage': [_SIDEBAR_CACHE_KEY],
    'TaxAccountingReportingStrategiesPage': [_SIDEBAR_CACHE_KEY],
    'TaxPlanningPage': [_SIDEBAR_CACHE_KEY],
    'UserEducationPage': [_SIDEBAR_CACHE_KEY],
    'WebVulnerabilitiesPage': [_SIDEBAR_CACHE_KEY],
}


def _clear_for_model(model_name):
    for key in _MODEL_CACHE_KEYS.get(model_name, []):
        cache.delete(key)


@receiver(post_save)
def on_model_save(sender, **kwargs):
    _clear_for_model(sender.__name__)


@receiver(post_delete)
def on_model_delete(sender, **kwargs):
    _clear_for_model(sender.__name__)
