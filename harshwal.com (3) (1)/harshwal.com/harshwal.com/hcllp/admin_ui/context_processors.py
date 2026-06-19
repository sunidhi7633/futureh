from __future__ import annotations

from django.core.cache import cache


def admin_legacy_sidebar(request):
    """
    Sidebar data for the custom admin panel (legacy template CMS).

    Provides additional-service (Option 2) items for the "Additional Services" list.
    """
    cached = cache.get("admin_sidebar_generic_services_v2")
    if cached is not None:
        return cached

    try:
        from django.apps import apps

        model_names = [
            "AccountingPoliciesPage",
            "AccountingSoftwareImplementationPage",
            "AccountsPayableReceivablePage",
            "AuditPreparationPage",
            "BusinessPersonalTaxPage",
            "CasinoAuditPage",
            "CloudSecurityPage",
            "DisasterRecoveryPage",
            "EncryptionPage",
            "FinancialAccountingPage",
            "FTRServicePage",
            "GeneralLedgerReconstructionPage",
            "GovernmentAuditPage",
            "HRConsultingPage",
            "IncomeTaxPage",
            "InformationSystemAuditPage",
            "InternalAuditPage",
            "InternationalTaxPage",
            "NetworkDefenseAuditPage",
            "NotForProfitTax990Page",
            "OutsourcedAccountingPage",
            "OutsourcedAuditSupportPage",
            "OutsourcedBookkeepingPage",
            "OutsourcedTaxPreparationPage",
            "PayrollServicesPage",
            "PenetrationTestingPage",
            "StateLocalTaxPage",
            "TaxAccountingReportingStrategiesPage",
            "TaxPlanningPage",
            "UserEducationPage",
            "WebVulnerabilitiesPage",
        ]

        services = []
        for model_name in model_names:
            Model = apps.get_model("core", model_name)
            qs = Model.objects.filter(is_active=True).order_by("category", "order", "service_name")
            if qs.exists():
                for obj in qs:
                    services.append(
                        {
                            "id": obj.pk,
                            "service_name": obj.service_name,
                            "slug": obj.slug,
                            "category": obj.category,
                            "model": model_name,
                            "create_new": False,
                        }
                    )
            else:
                services.append(
                    {
                        "id": "",
                        "service_name": Model._meta.verbose_name.title(),
                        "slug": "",
                        "category": "",
                        "model": model_name,
                        "create_new": True,
                    }
                )
    except Exception:
        services = []

    # ── Industries sidebar list ────────────────────────────────────────────
    try:
        from industries.models import Industry as _Industry
        industries = list(
            _Industry.objects.filter(is_active=True)
            .order_by('group', 'order', 'name')
            .values('id', 'name', 'slug', 'group')
        )
    except Exception:
        industries = []

    payload = {"admin_generic_services": services, "admin_industries": industries}
    cache.set("admin_sidebar_generic_services_v2", payload, 120)
    return payload

