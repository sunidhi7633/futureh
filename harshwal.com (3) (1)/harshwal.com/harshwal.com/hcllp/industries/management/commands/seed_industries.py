from django.core.management.base import BaseCommand

from industries.models import Industry

INITIAL_INDUSTRIES = [
    # ── Government ──────────────────────────────────────────────────────────
    {
        'name': 'State & Local Government',
        'group': 'government',
        'order': 1,
        'hero_tag': 'Government Solutions',
        'hero_title': 'State & Local Government',
        'hero_subtitle': (
            'Expert audit, accounting, and financial consulting services for '
            'government entities at every level — from city halls to state agencies.'
        ),
        'cta_title': 'Ready to Serve Your Community Better?',
        'cta_text': 'Our government specialists deliver compliant, transparent financial solutions tailored to public-sector requirements.',
    },
    {
        'name': 'California Housing Authorities',
        'group': 'government',
        'order': 2,
        'hero_tag': 'Housing Authority Solutions',
        'hero_title': 'California Housing Authorities',
        'hero_subtitle': (
            'Comprehensive audit, accounting and compliance services for California '
            'Housing Authorities, ensuring HUD compliance and financial transparency.'
        ),
        'cta_title': 'Expert Housing Authority Support',
        'cta_text': 'Compliance-focused financial services tailored for California housing agencies.',
    },
    # ── Tribal ──────────────────────────────────────────────────────────────
    {
        'name': 'Native Tribes & Tribal Government',
        'group': 'tribal',
        'order': 3,
        'hero_tag': 'Tribal Solutions',
        'hero_title': 'Native Tribes & Tribal Government',
        'hero_subtitle': (
            'Specialized financial and audit services that respect tribal sovereignty '
            'while meeting federal compliance requirements for tribal nations.'
        ),
        'cta_title': 'Tribal Finance Expertise',
        'cta_text': 'We understand tribal governance and deliver culturally informed, compliant financial services.',
    },
    {
        'name': 'Native American Audits',
        'group': 'tribal',
        'order': 4,
        'hero_tag': 'Tribal Audit Solutions',
        'hero_title': 'Native American Audits',
        'hero_subtitle': (
            'Specialized audit services for Native American tribes, tribal enterprises, '
            'and organizations — meeting federal Single Audit and BIA requirements.'
        ),
        'cta_title': 'Trusted Tribal Audit Partner',
        'cta_text': 'Decades of experience supporting Native American financial accountability and federal compliance.',
    },
    # ── Who We Serve ─────────────────────────────────────────────────────────
    {
        'name': 'Not-for-Profit Organizations',
        'group': 'who_we_serve',
        'order': 5,
        'hero_tag': 'Nonprofit Solutions',
        'hero_title': 'Not-for-Profit Organizations',
        'hero_subtitle': (
            'Audit, tax (Form 990) and accounting services that keep your mission moving '
            'forward while maintaining full donor and regulatory transparency.'
        ),
        'cta_title': 'Support Your Mission',
        'cta_text': 'We help nonprofits stay compliant so you can focus on impact.',
    },
    {
        'name': 'Charter Schools',
        'group': 'who_we_serve',
        'order': 6,
        'hero_tag': 'Education Solutions',
        'hero_title': 'Charter Schools',
        'hero_subtitle': (
            'Financial audit and compliance services tailored to charter school requirements, '
            'including LCFF, federal programs and state reporting standards.'
        ),
        'cta_title': 'Empowering Education Finance',
        'cta_text': 'We ensure charter schools meet all financial reporting standards with minimal disruption to operations.',
    },
    {
        'name': 'School & Special Districts',
        'group': 'who_we_serve',
        'order': 7,
        'hero_tag': 'District Solutions',
        'hero_title': 'School & Special Districts',
        'hero_subtitle': (
            'Audit and accounting support for school districts and special districts '
            'across California — from K-12 to water and utility districts.'
        ),
        'cta_title': 'District Finance Experts',
        'cta_text': 'Reliable financial oversight for public educational and special district institutions.',
    },
    # ── Small Business ────────────────────────────────────────────────────────
    {
        'name': 'Small Business Accounting',
        'group': 'small_business',
        'order': 8,
        'hero_tag': 'Small Business Solutions',
        'hero_title': 'Small Business Accounting',
        'hero_subtitle': (
            'Comprehensive accounting services to help your small business thrive — '
            'from financial statements and payroll to tax planning and consulting.'
        ),
        'cta_title': 'Grow Your Business',
        'cta_text': 'Let us handle the numbers so you can focus on what you do best.',
    },
    {
        'name': 'Small Business Bookkeeping',
        'group': 'small_business',
        'order': 9,
        'hero_tag': 'Bookkeeping Solutions',
        'hero_title': 'Small Business Bookkeeping',
        'hero_subtitle': (
            'Accurate, reliable bookkeeping services tailored for small businesses — '
            'keeping your records clean, your cash flow visible, and your taxes ready.'
        ),
        'cta_title': 'Clean Books, Clear Mind',
        'cta_text': 'Professional bookkeeping that keeps your business financially healthy year-round.',
    },
    # ── Healthcare ────────────────────────────────────────────────────────────
    {
        'name': 'Healthcare',
        'group': 'healthcare',
        'order': 10,
        'hero_tag': 'Healthcare Solutions',
        'hero_title': 'Healthcare Industry',
        'hero_subtitle': (
            'Specialized financial audit and compliance services for hospitals, clinics '
            'and healthcare organizations navigating complex regulatory environments.'
        ),
        'cta_title': 'Healthcare Finance Experts',
        'cta_text': 'We navigate complex healthcare regulations to keep you compliant and financially healthy.',
    },
    {
        'name': 'FQHC Clinics',
        'group': 'healthcare',
        'order': 11,
        'hero_tag': 'FQHC Solutions',
        'hero_title': 'FQHC Clinics',
        'hero_subtitle': (
            'Expert audit and compliance services for Federally Qualified Health Centers '
            '— including UDS reporting, federal grant compliance, and cost reports.'
        ),
        'cta_title': 'FQHC Compliance Partner',
        'cta_text': 'Specialized support for health centers serving underserved communities across California.',
    },
    # ── Gaming & Hospitality ──────────────────────────────────────────────────
    {
        'name': 'Gaming Enterprises & Hospitality',
        'group': 'gaming',
        'order': 12,
        'hero_tag': 'Gaming Solutions',
        'hero_title': 'Gaming Enterprises & Hospitality',
        'hero_subtitle': (
            'Comprehensive audit and financial services for gaming enterprises and hospitality '
            'businesses — meeting NIGC, state gaming board, and tribal compact requirements.'
        ),
        'cta_title': 'Gaming Industry Expertise',
        'cta_text': 'We understand the unique regulatory landscape of the gaming and hospitality industry.',
    },
    {
        'name': 'Casinos',
        'group': 'gaming',
        'order': 13,
        'hero_tag': 'Casino Solutions',
        'hero_title': 'Casino Audit & Finance',
        'hero_subtitle': (
            'Specialized casino audit and accounting services with deep regulatory expertise '
            '— serving both tribal and commercial casinos with precision and integrity.'
        ),
        'cta_title': 'Casino Finance Experts',
        'cta_text': 'Full-service financial solutions for tribal and commercial casinos.',
    },
]


class Command(BaseCommand):
    help = 'Seed initial industry pages with default content.'

    def handle(self, *args, **options):
        created_count = 0
        skipped_count = 0

        for data in INITIAL_INDUSTRIES:
            obj, was_created = Industry.objects.get_or_create(
                name=data['name'],
                defaults={
                    'group': data.get('group', 'government'),
                    'order': data.get('order', 0),
                    'hero_tag': data.get('hero_tag', 'Industry Solutions'),
                    'hero_title': data.get('hero_title', data['name']),
                    'hero_subtitle': data.get('hero_subtitle', ''),
                    'cta_title': data.get('cta_title', 'Ready to Work With Us?'),
                    'cta_text': data.get('cta_text', ''),
                    'cta_button_text': 'Contact Us',
                    'cta_button_link': '/contact/',
                    'is_active': True,
                },
            )
            if was_created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'  Created : {obj.name}  (/{obj.slug}/)'))
            else:
                skipped_count += 1
                self.stdout.write(f'  Exists  : {obj.name}')

        self.stdout.write(
            self.style.SUCCESS(
                f'\nDone — {created_count} created, {skipped_count} already existed.'
            )
        )
