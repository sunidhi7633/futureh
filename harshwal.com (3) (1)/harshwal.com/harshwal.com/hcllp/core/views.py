from django.apps import apps
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme
import json


@require_POST
def track_click(request):
    try:
        data        = json.loads(request.body)
        from core.models import ClickLog
        ClickLog.objects.create(
            ip_address=request.META.get('REMOTE_ADDR'),
            session_key=request.session.session_key or '',
            path=data.get('path', '')[:500],
            element=data.get('element', '')[:20],
            text=data.get('text', '')[:200],
            href=data.get('href', '')[:500],
        )
    except Exception:
        pass
    return JsonResponse({'ok': True})


def _service_hero_context(option: str):
    presets = {
        "trust": {
            "tagline": "TRUST. INTEGRITY. RESULTS.",
            "subtitle": "Trusted guidance, modern tools, and a team that delivers measurable results.",
            "pillars": ["Strategic planning", "Transparent communication", "Reliable delivery", "Long-term support"],
        },
        "mission": {
            "tagline": "GOVERNMENT. SERVED RIGHT.",
            "subtitle": "Compliance-first execution with the speed and clarity your organization needs.",
            "pillars": ["Compliance aligned", "Audit ready", "Risk reduction", "Actionable reporting"],
        },
        "partnership": {
            "tagline": "YOUR GOVERNMENT FINANCE PARTNER.",
            "subtitle": "A partner model built for ongoing operational strength and smarter decisions.",
            "pillars": ["Collaborative approach", "Process improvement", "Performance insights", "Scalable support"],
        },
    }
    return presets.get(option or "", presets["trust"]).copy()


from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from django.template import loader
from django.template.exceptions import TemplateDoesNotExist
from .models import (
    SiteSetting,
    Stat,
    AboutSection,
    ServiceSection,
    Service,
    HeroSlide,
    WhyChooseSection,
    BlogPost,
    # Sample homepage UI (admin-editable concept page)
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
    News,
    NewsPageSettings,
    FinancialAuditPage,
    EmployeeBenefitPlanAuditPage,
    IndirectCostAutomationPage,
    InformationTechnologyPage,
    ITSecurityAuditPage,
    SageIntacctPage,
    SecurityPage,
    SylogistPage,
    AboutUsPage,
    TaxPreparationPage,
    VirtualAuditPage,
    VirtualBookkeepingPage,
    VirtualBusinessManagerPage,
    BusinessManagerBenefit,
    VirtualCFOPage,
    VirtualFinancialControllerPage,
    AccountingConsultingPage,
    CyberSecurityPage,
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
    ServicePage,
)
from .forms import RFPSubmissionForm
from .emails import send_rfp_admin_notification, send_rfp_user_confirmation
import logging as _logging
import threading as _threading
_rfp_log = _logging.getLogger(__name__)


def _send_rfp_emails_async(submission):
    """Fire both RFP emails in a background thread so the redirect is instant."""
    admin_ok = send_rfp_admin_notification(submission)
    user_ok  = send_rfp_user_confirmation(submission)
    _rfp_log.info('RFP emails sent id=%s admin=%s user=%s', submission.pk, admin_ok, user_ok)


@require_POST
def submit_rfp(request):
    """Dedicated RFP POST endpoint — works from any page on the site."""
    form = RFPSubmissionForm(request.POST, request.FILES)
    # Only redirect back to our own site — never to an attacker-supplied
    # external URL (open-redirect / phishing protection).
    candidate = request.POST.get('next') or request.META.get('HTTP_REFERER') or '/'
    if url_has_allowed_host_and_scheme(candidate, allowed_hosts={request.get_host()}):
        next_url = candidate
    else:
        next_url = '/'
    if form.is_valid():
        try:
            submission = form.save()
        except Exception:
            _rfp_log.exception('RFP save failed')
            messages.error(request, 'There was a problem saving your submission. Please try again.')
            return redirect(next_url)
        _threading.Thread(target=_send_rfp_emails_async, args=(submission,), daemon=True).start()
        messages.success(request, 'Thank you! Your RFP has been submitted successfully. A confirmation email has been sent to your email address.')
    else:
        messages.error(request, 'Please correct the errors in the form.')
        _rfp_log.warning('RFP form invalid: %s', form.errors)
    return redirect(next_url)


LEGACY_SERVICE_VIEWS = {
    "financial-audit": "financial_audit",
    "employee-benefit-plan-audit": "employee_benefit_plan_audit",
    "tax-preparation": "tax_preparation_view",
    "virtual-audit": "virtual_audit_view",
    "virtual-bookkeeping": "virtual_bookkeeping_view",
    "virtual-business-manager": "virtual_business_manager_view",
    "virtual-cfo": "virtual_cfo_view",
    "virtual-financial-controller": "virtual_financial_controller_view",
    "accounting-consulting": "accounting_consulting_view",
    "cyber-security": "cyber_security_view",
    "it-security-audit": "it_security_audit_view",
    "information-technology": "information_technology_view",
    "security": "security_view",
    "sylogist": "sylogist_view",
    "sage-intacct": "sage_intacct_view",
    "indirect-cost-automation": "indirect_cost_automation_view",
}

ADDITIONAL_SERVICE_MODELS = {
    "accounting-policies": "AccountingPoliciesPage",
    "accounting-software-implementation": "AccountingSoftwareImplementationPage",
    "accounts-payable-receivable": "AccountsPayableReceivablePage",
    "audit-preparation": "AuditPreparationPage",
    "business-personal-tax": "BusinessPersonalTaxPage",
    "casino-audit": "CasinoAuditPage",
    "cloud-security": "CloudSecurityPage",
    "disaster-recovery": "DisasterRecoveryPage",
    "encryption": "EncryptionPage",
    "financial-accounting": "FinancialAccountingPage",
    "ftr-service": "FTRServicePage",
    "general-ledger-reconstruction": "GeneralLedgerReconstructionPage",
    "government-audit": "GovernmentAuditPage",
    "hr-consulting": "HRConsultingPage",
    "income-tax": "IncomeTaxPage",
    "information-system-audit": "InformationSystemAuditPage",
    "internal-audit": "InternalAuditPage",
    "international-tax": "InternationalTaxPage",
    "network-defense-audit": "NetworkDefenseAuditPage",
    "not-for-profit-tax-990": "NotForProfitTax990Page",
    "outsourced-accounting": "OutsourcedAccountingPage",
    "outsourced-audit-support": "OutsourcedAuditSupportPage",
    "outsourced-bookkeeping": "OutsourcedBookkeepingPage",
    "outsourced-tax-preparation": "OutsourcedTaxPreparationPage",
    "payroll-services": "PayrollServicesPage",
    "penetration-testing": "PenetrationTestingPage",
    "state-local-tax": "StateLocalTaxPage",
    "tax-accounting-reporting-strategies": "TaxAccountingReportingStrategiesPage",
    "tax-planning": "TaxPlanningPage",
    "user-education": "UserEducationPage",
    "web-vulnerabilities": "WebVulnerabilitiesPage",
}


def home(request):
    if request.method == 'POST':
        rfp_form = RFPSubmissionForm(request.POST, request.FILES)
        if rfp_form.is_valid():
            try:
                submission = rfp_form.save()
            except Exception:
                import logging
                logging.getLogger(__name__).exception('RFP save failed')
                messages.error(request, 'There was a problem saving your submission. Please try again.')
                rfp_form = RFPSubmissionForm()
            else:
                admin_email_sent = send_rfp_admin_notification(submission)
                user_email_sent = send_rfp_user_confirmation(submission)
                if admin_email_sent and user_email_sent:
                    messages.success(request, 'Thank you! Your RFP has been submitted successfully. A confirmation email has been sent to your email address.')
                else:
                    messages.success(request, 'Thank you! Your RFP has been submitted successfully. We will contact you soon.')
                return redirect('sample_homepage_ui')
        else:
            messages.error(request, 'Please correct the errors in the form.')
    else:
        rfp_form = RFPSubmissionForm()
    
    blogs = list(BlogPost.objects.filter(is_active=True).order_by('-created_at')[:3])

    context = {
        'site': SiteSetting.objects.first(),
        'slides': HeroSlide.objects.filter(is_active=True).order_by("order", "id"),
        'stats': Stat.objects.filter(is_active=True),
        'about': AboutSection.objects.first(),
        'service_section': ServiceSection.objects.first(),
        'services': Service.objects.filter(is_active=True),
        'why_choose': WhyChooseSection.objects.first(),
        'rfp_form': rfp_form,
        'blogs': blogs,
    }
    return render(request, 'core/home.html', context)


def _load_sample_homepage_data():
    """Load homepage data from core/data/homepage_data.json."""
    import json
    import os
    data_path = os.path.join(os.path.dirname(__file__), 'data', 'homepage_data.json')
    with open(data_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def sample_homepage_ui(request):
    """
    Proposed homepage UI concept page (`/sample-homepage-ui/`).

    Content for every section is admin-editable via the dedicated `Sample*`
    models. If a section has no DB row yet, the JSON file at
    `core/data/homepage_data.json` is used as a fallback so the page keeps
    rendering before seeding.
    """
    from types import SimpleNamespace

    if request.method == 'POST':
        rfp_form = RFPSubmissionForm(request.POST, request.FILES)
        if rfp_form.is_valid():
            try:
                submission = rfp_form.save()
            except Exception:
                import logging
                logging.getLogger(__name__).exception('RFP save failed')
                messages.error(request, 'There was a problem saving your submission. Please try again.')
                rfp_form = RFPSubmissionForm()
            else:
                admin_email_sent = send_rfp_admin_notification(submission)
                user_email_sent = send_rfp_user_confirmation(submission)
                if admin_email_sent and user_email_sent:
                    messages.success(request, 'Thank you! Your RFP has been submitted successfully. A confirmation email has been sent to your email address.')
                else:
                    messages.success(request, 'Thank you! Your RFP has been submitted successfully. We will contact you soon.')
                return redirect('sample_homepage_ui')
        else:
            messages.error(request, 'Please correct the errors in the form.')
    else:
        rfp_form = RFPSubmissionForm()

    json_data = _load_sample_homepage_data()

    # ─── Hero slides ─────────────────────────────────────────────────────
    db_slides = list(SampleHeroSlide.objects.filter(is_active=True).order_by("order", "id"))
    slides = db_slides or json_data.get("slides", [])

    # ─── Stats counter cards ─────────────────────────────────────────────
    db_stats = list(SampleStat.objects.filter(is_active=True).order_by("order", "id"))
    stats = db_stats or json_data.get("stats", [])

    # ─── Singletons — about / service header / why-choose / blog / cta ───
    _db_about = SampleAboutSection.objects.first()
    json_about = json_data.get("about", {})
    about = _db_about or json_about

    # Split the about heading into two display lines
    if isinstance(about, dict):
        _about_title_1 = about.get("title", "")
        _about_title_2 = about.get("title_line2", "")
    else:
        _full = getattr(about, "title", "") or ""
        _idx = -1
        for _m in ["“We Make", '"We Make', "‘We Make"]:
            _i = _full.find(_m)
            if _i > 0:
                _idx = _i
                break
        if _idx > 0:
            _about_title_1 = _full[:_idx].strip()
            _about_title_2 = _full[_idx:]
        else:
            _about_title_1 = _full
            _about_title_2 = ""

    about_image_url = (
        _db_about.image.url if _db_about and _db_about.image
        else json_about.get("image", {}).get("url", "")
    )
    service_section = SampleServiceSection.objects.first() or json_data.get("service_section", {})
    why_choose = SampleWhyChooseSection.objects.first() or json_data.get("why_choose", {})
    blog_section = SampleBlogSection.objects.first() or json_data.get("blog_section", {})
    site = SampleSiteSetting.objects.first() or json_data.get("site", {})

    # ─── Service cards ───────────────────────────────────────────────────
    db_services = SampleService.objects.filter(is_active=True).order_by("order", "id")
    if db_services.exists():
        # Normalise so `service.details` is always an iterable list of strings
        services = [
            SimpleNamespace(
                icon=s.icon,
                title=s.title,
                tagline=s.tagline,
                description=s.description,
                details=s.details_list,
                link=s.link,
            )
            for s in db_services
        ]
    else:
        services = json_data.get("services", [])

    # ─── Blog cards ──────────────────────────────────────────────────────
    blogs = list(BlogPost.objects.filter(is_active=True).order_by("-created_at")[:3])

    context = {
        "site": site,
        "slides": slides,
        "stats": stats,
        "about": about,
        "about_title_1": _about_title_1,
        "about_title_2": _about_title_2,
        "about_image_url": about_image_url,
        "service_section": service_section,
        "services": services,
        "why_choose": why_choose,
        "blog_section": blog_section,
        "blogs": blogs,
        "rfp_form": rfp_form,
    }
    return render(request, "core/home_sample_ui.html", context)


_SERVICE_CATEGORY_SLUGS = {
    'auditing-assurance':  'auditing',
    'accounting-services': 'accounting',
    'tax-services':        'tax',
    'it-services':         'it',
}


def service_detail(request, slug):
    """
    Legacy-template service route:

    - prefers existing legacy service views/templates (the "old system")
    - supports dedicated additional-service models (Option 2)
    """
    # ── Category overview pages (footer_page model) ───────────────────────
    if slug in _SERVICE_CATEGORY_SLUGS:
        from footer.models import FooterPage
        page_type = _SERVICE_CATEGORY_SLUGS[slug]
        page = FooterPage.get_or_create_page(page_type)
        sections = page.sections.order_by('order', 'pk')
        from dynamic_services.models import DynamicService as _DSCat
        sub_services = list(
            _DSCat.objects.filter(category=slug, is_active=True).order_by('order', 'name')
        )
        return render(request, 'footer/footer_page.html', {
            'page':         page,
            'sections':     sections,
            'sub_services': sub_services,
        })

    # ── New dynamic service system takes priority ──────────────────────────
    try:
        from dynamic_services.models import DynamicService as _DS
        ds = _DS.objects.filter(slug=slug, is_active=True).first()
        if ds:
            hero = getattr(ds, 'hero', None)
            sections = ds.content_sections.order_by('order')
            rich_sections = ds.rich_sections.order_by('order')
            slider_items = ds.slider_items.order_by('order')
            faqs = ds.faqs.order_by('order')
            return render(request, 'dynamic_services/service_detail.html', {
                'service': ds,
                'hero': hero,
                'sections': sections,
                'rich_sections': rich_sections,
                'slider_items': slider_items,
                'faqs': faqs,
            })
    except Exception:
        pass
    # ── Legacy routing below ───────────────────────────────────────────────
    additional_model_name = ADDITIONAL_SERVICE_MODELS.get(slug)
    if additional_model_name:
        model = apps.get_model("core", additional_model_name)
        page = model.objects.filter(is_active=True).order_by("order", "id").first()
        if page is None:
            from django.http import Http404

            raise Http404("Service page not configured")

        hero = _service_hero_context(getattr(page, "hero_option", "trust"))
        if getattr(page, "hero_tagline", ""):
            hero["tagline"] = page.hero_tagline
        if getattr(page, "hero_subtitle", ""):
            hero["subtitle"] = page.hero_subtitle

        tpl = f"core/services/{slug}.html"
        return render(
            request,
            tpl,
            {
                "site": SiteSetting.objects.first(),
                "service": page,
                "hero": hero,
            },
        )

    legacy_view_name = LEGACY_SERVICE_VIEWS.get(slug)
    if legacy_view_name and legacy_view_name in globals():
        return globals()[legacy_view_name](request)

    # Static legacy template fallback (if present).
    legacy_template = f"core/services/{slug}.html"
    try:
        loader.get_template(legacy_template)
    except TemplateDoesNotExist:
        from django.http import Http404

        raise Http404("Service page not found")
    return render(request, legacy_template, {"site": SiteSetting.objects.first()})


def services_index(request):
    service_pages = list(ServicePage.objects.filter(is_active=True).order_by("order", "name").values("name", "slug"))
    legacy_slugs = list(LEGACY_SERVICE_VIEWS.keys())
    additional_slugs = list(ADDITIONAL_SERVICE_MODELS.keys())
    context = {
        "site": SiteSetting.objects.first(),
        "service_pages": service_pages,
        "legacy_slugs": legacy_slugs,
        "additional_slugs": additional_slugs,
    }
    return render(request, "core/services/index.html", context)


def service_category(request, category_slug):
    from dynamic_services.models import DynamicService
    from django.http import Http404

    # Validate the category slug exists in choices
    valid = dict(DynamicService.CATEGORY_CHOICES)
    if category_slug not in valid:
        raise Http404("Category not found")

    category_label = valid[category_slug]
    services = (
        DynamicService.objects
        .filter(category=category_slug, is_active=True)
        .prefetch_related('hero')
        .order_by('order', 'name')
    )

    return render(request, 'core/service_category.html', {
        'category_slug': category_slug,
        'category_label': category_label,
        'services': services,
    })


def about(request):
    context = {
        'site': SiteSetting.objects.first(),
    }
    return render(request, 'core/about.html', context)


def financial_audit(request):
    page = FinancialAuditPage.objects.first()
    context = {
        'site': SiteSetting.objects.first(),
        'page': page,
        'service_cards': page.service_cards.filter(is_active=True) if page else [],
        'why_choose_points': page.why_choose_points.filter(is_active=True) if page else [],
        'process_steps': page.process_steps.filter(is_active=True) if page else [],
        'value_points': page.value_points.filter(is_active=True) if page else [],
        'faqs': page.faqs.filter(is_active=True) if page else [],
    }
    return render(request, 'core/services/financial-audit.html', context)


def employee_benefit_plan_audit(request):
    page = EmployeeBenefitPlanAuditPage.objects.prefetch_related(
        'plan_types', 'solutions', 'why_choose_points', 'pricing_cards'
    ).first()
    context = {
        'page': page,
        'plan_types': page.plan_types.all() if page else [],
        'solutions': page.solutions.all() if page else [],
        'why_choose_points': page.why_choose_points.all() if page else [],
        'pricing_cards': page.pricing_cards.all() if page else [],
    }
    return render(request, 'core/services/employee-benefit-plan-audit.html', context)


def indirect_cost_automation_view(request):
    page = get_object_or_404(IndirectCostAutomationPage)
    context = {
        'page': page,
        'features': page.features.all(),
    }
    return render(request, 'core/services/indirect-cost-automation.html', context)


def information_technology_view(request):
    page = get_object_or_404(InformationTechnologyPage)
    context = {
        'page': page,
        'benefits': page.benefits.all(),
        'expertise_apps': page.expertise_apps.all(),
        'software_products': page.software_products.all(),
        'consulting_services': page.consulting_services.all(),
    }
    return render(request, 'core/services/information-technology.html', context)


def it_security_audit_view(request):
    page = get_object_or_404(ITSecurityAuditPage)
    context = {
        'page': page,
        'services': page.services.all(),
        'why_choose_points': page.why_choose_points.all(),
    }
    return render(request, 'core/services/it-security-audit.html', context)


def sage_intacct_view(request):
    page = get_object_or_404(SageIntacctPage)
    context = {
        'page': page,
    }
    return render(request, 'core/services/sage-intacct.html', context)

def sylogist_view(request):
    """View for Sylogist page"""
    page = get_object_or_404(SylogistPage)
    
    context = {
        'page': page,
        'modules': page.modules.all(),
    }
    
    return render(request, 'core/services/sylogist.html', context)

def about_us_view(request):
    """View for About Us page"""
    page = get_object_or_404(AboutUsPage)
    
    context = {
        'page': page,
        'values': page.values.all(),
        'client_types': page.client_types.all(),
        'advantages': page.advantages.all(),
    }
    
    return render(request, 'core/about-us.html', context)


def tax_preparation_view(request):
    """View for Tax Preparation Services page"""
    page = get_object_or_404(TaxPreparationPage)
    
    context = {
        'page': page,
        'tax_services': page.tax_services.all(),
    }
    
    return render(request, 'core/services/tax-preparation.html', context)


def virtual_audit_view(request):
    """View for Virtual Audit Services page"""
    page = get_object_or_404(VirtualAuditPage)

    context = {
        'page': page,
        'benefits': page.benefits.all(),
        'service_types': page.service_types.all(),
    }

    return render(request, 'core/services/virtual-audit.html', context)

def virtual_bookkeeping_view(request):
    """View for Virtual Bookkeeping Services page"""
    page = get_object_or_404(VirtualBookkeepingPage)

    context = {
        'page': page,
        'advantages': page.advantages.all(),
    }

    return render(request, 'core/services/virtual-bookkeeping.html', context)

# =========================
# PLACEHOLDER VIEWS
# =========================
def government_audit(request):
    return HttpResponse("")

def casino_audit(request):
    return HttpResponse("")

def internal_audit(request):
    return HttpResponse("")

def ftr_service(request):
    return HttpResponse("")

def accounting_software_implementation(request):
    return HttpResponse("")

def accounts_payable_receivable(request):
    return HttpResponse("")

def general_ledger_reconstruction(request):
    return HttpResponse("")

def payroll_services(request):
    return HttpResponse("")

def financial_accounting(request):
    return HttpResponse("")

def income_tax(request):
    return HttpResponse("")

def international_tax(request):
    return HttpResponse("")

def business_personal_tax(request):
    return HttpResponse("")

def state_local_tax(request):
    return HttpResponse("")

def not_for_profit_tax_990(request):
    return HttpResponse("")

def tax_accounting_reporting_strategies(request):
    return HttpResponse("")

def tax_planning(request):
    return HttpResponse("")

def outsourced_accounting(request):
    return HttpResponse("")

def outsourced_bookkeeping(request):
    return HttpResponse("")

def outsourced_tax_preparation(request):
    return HttpResponse("")

def outsourced_audit_support(request):
    return HttpResponse("")

def virtual_cfo(request):
    return HttpResponse("")

# def virtual_business_manager(request):
#     return HttpResponse("")

def information_system_audit(request):
    return HttpResponse("")

def it_security(request):
    return HttpResponse("")

def audit_preparation(request):
    return HttpResponse("")

def hr_consulting(request):
    return HttpResponse("")

def accounting_policies(request):
    return HttpResponse("")

# def sylogist(request):
#     return HttpResponse("")

def penetration_testing(request):
    return HttpResponse("")

def web_vulnerabilities(request):
    return HttpResponse("")

def network_defense_audit(request):
    return HttpResponse("")

def encryption(request):
    return HttpResponse("")

def cloud_security(request):
    return HttpResponse("")

def user_education(request):
    return HttpResponse("")

def disaster_recovery(request):
    return HttpResponse("")

def security_view(request):
    """View for Security/Cybersecurity page"""
    page = get_object_or_404(SecurityPage)
    
    context = {
        'page': page,
        'benefits': page.benefits.all(),
        'focus_points': page.focus_points.all(),
        'audit_processes': page.audit_processes.all(),
        'deliverables': page.deliverables.all(),
        'tools': page.tools.all(),
    }
    
    return render(request, 'core/services/security.html', context)


def virtual_business_manager_view(request):
    """View for Virtual Business Manager page"""
    page = get_object_or_404(VirtualBusinessManagerPage)

    context = {
        'page': page,
        'benefits': page.benefits.all(),
    }

    return render(request, 'core/services/virtual-business-manager.html', context)

def virtual_cfo_view(request):
    """View for Virtual CFO Services page"""
    page = VirtualCFOPage.objects.first()
    
    if not page:
        from django.http import Http404
        raise Http404("Page not found")

    context = {
        'page': page,
        'services': page.services.all(),
    }

    return render(request, 'core/services/virtual-cfo.html', context)

def virtual_financial_controller_view(request):
    """View for Virtual Financial Controller page"""
    page = VirtualFinancialControllerPage.objects.first()
    
    if not page:
        from django.http import Http404
        raise Http404("Page not found")

    context = {
        'page': page,
        'services': page.services.all(),
    }

    return render(request, 'core/services/virtual-financial-controller.html', context)


def accounting_consulting_view(request):
    """View for Accounting Consulting Services page"""
    page = AccountingConsultingPage.objects.first()
    
    if not page:
        from django.http import Http404
        raise Http404("Page not found")

    context = {
        'page': page,
        'reasons': page.reasons.all(),
    }

    return render(request, 'core/services/accounting-consulting.html', context)

def cyber_security_view(request):
    """View for Cyber Security page"""
    page = CyberSecurityPage.objects.first()
    
    if not page:
        from django.http import Http404
        raise Http404("Page not found")

    context = {
        'page': page,
        'services': page.services.all(),
        'reasons': page.reasons.all(),
    }

    return render(request, 'core/services/cyber-security.html', context)


# ── News public views ─────────────────────────────────────────────────────────

def news_list(request):
    articles = News.objects.filter(is_active=True).order_by('-date', 'order')
    settings = NewsPageSettings.get_settings()
    return render(request, 'news/news_list.html', {
        'articles': articles,
        'settings': settings,
    })


def news_detail(request, slug):
    from django.shortcuts import get_object_or_404
    article  = get_object_or_404(News, slug=slug, is_active=True)
    settings = NewsPageSettings.get_settings()
    return render(request, 'news/news_detail.html', {
        'article': article,
        'settings': settings,
    })
