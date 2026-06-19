from __future__ import annotations

from django.core.management.base import BaseCommand

from core.models import (
    SiteSetting,
    Stat,
    AboutSection,
    ServiceSection,
    Service,
    WhyChooseSection,
    BlogPost,
)


class Command(BaseCommand):
    help = "Seed realistic dummy data for the sample homepage preview"

    def handle(self, *args, **kwargs):
        self._seed_site_settings()
        self._seed_stats()
        self._seed_about()
        self._seed_service_section()
        self._seed_services()
        self._seed_why_choose()
        self._seed_blogs()
        self.stdout.write(self.style.SUCCESS("Sample homepage data seeded successfully."))

    # ──────────────────────────────────────────────────────────────────────────
    def _seed_site_settings(self):
        if SiteSetting.objects.exists():
            self.stdout.write(self.style.WARNING("SiteSetting already exists — skipping."))
            return
        SiteSetting.objects.create(footer_year="2026")
        self.stdout.write(self.style.SUCCESS("Created: SiteSetting (footer_year=2026)"))

    # ──────────────────────────────────────────────────────────────────────────
    def _seed_stats(self):
        stats = [
            ("20+", "Years of Excellence", 1),
            ("400+", "Government Clients Served", 2),
            ("CPA-Led", "Advisory Team", 3),
            ("50+", "Audit & Compliance Specialists", 4),
        ]
        for number, label, order in stats:
            obj, created = Stat.objects.get_or_create(
                label=label,
                defaults={"number": number, "order": order, "is_active": True},
            )
            self._log(created, f"Stat: {number} {label}")

    # ──────────────────────────────────────────────────────────────────────────
    def _seed_about(self):
        if AboutSection.objects.exists():
            self.stdout.write(self.style.WARNING("AboutSection already exists — skipping."))
            return

        description = (
            "<p>Harshwal &amp; Company LLP is a nationally recognized CPA firm dedicated exclusively "
            "to government, Tribal Nations, and public sector organizations. For over 15 years, we "
            "have delivered audit, accounting, tax, and IT security services that meet the highest "
            "standards of accuracy, transparency, and compliance.</p>"
            "<p>Our team of certified public accountants and subject-matter experts brings deep "
            "domain knowledge in governmental accounting standards (GASB), federal grant compliance, "
            "Single Audit requirements, and Tribal finance regulations — so you can focus on serving "
            "your community while we handle the financial complexities.</p>"
            "<p>From financial statement audits for Tribal gaming enterprises to outsourced CFO "
            "services for municipal agencies, we tailor every engagement to the specific regulatory "
            "environment and mission objectives of our clients.</p>"
        )

        AboutSection.objects.create(
            subtitle="About Harshwal & Company LLP",
            title="A Government-Focused CPA Firm You Can Trust",
            description=description,
            feature1_title="Government Finance Experts",
            feature1_text="Specialists in GASB, federal grants, Single Audit, and Tribal finance",
            feature2_title="Certified Public Accountants",
            feature2_text="CPA-led team with deep public sector and Tribal Nation experience",
            button_text="Learn More About Us",
            button_link="/about/",
            badge_number="20+",
            badge_text="Years of Excellence",
        )
        self.stdout.write(self.style.SUCCESS("Created: AboutSection"))

    # ──────────────────────────────────────────────────────────────────────────
    def _seed_service_section(self):
        obj, created = ServiceSection.objects.get_or_create(
            title="Our Core Services",
            defaults={"subtitle": "What We Do"},
        )
        self._log(created, "ServiceSection header")

    # ──────────────────────────────────────────────────────────────────────────
    def _seed_services(self):
        services = [
            {
                "icon": "fas fa-clipboard-check",
                "title": "Financial Audit Services",
                "description": (
                    "Independent financial statement audits conducted in accordance with GAAS, "
                    "GAGAS (Yellow Book), and federal Single Audit standards. We provide objective "
                    "assurance over government financial reporting and internal controls."
                ),
                "link": "/services/financial-audit-services/",
                "order": 1,
            },
            {
                "icon": "fas fa-landmark",
                "title": "Governmental Audit",
                "description": (
                    "Comprehensive compliance and performance audits for state, local, and Tribal "
                    "governments. Our certified auditors navigate complex regulatory frameworks "
                    "including OMB Uniform Guidance and Tribal gaming regulations."
                ),
                "link": "/services/governmental-audit/",
                "order": 2,
            },
            {
                "icon": "fas fa-calculator",
                "title": "Outsourced Accounting Services",
                "description": (
                    "Full-cycle accounting support — from general ledger maintenance and payroll "
                    "processing to month-end close and financial reporting — delivered by a "
                    "dedicated team of government accounting specialists."
                ),
                "link": "/services/outsourced-accounting-services/",
                "order": 3,
            },
            {
                "icon": "fas fa-chart-line",
                "title": "Virtual CFO Services",
                "description": (
                    "Executive-level financial leadership without the full-time cost. Our Virtual "
                    "CFO team provides strategic financial planning, budget oversight, cash flow "
                    "management, and board-level reporting for government entities of all sizes."
                ),
                "link": "/services/virtual-cfo-services/",
                "order": 4,
            },
            {
                "icon": "fas fa-dollar-sign",
                "title": "Tax & Compliance Services",
                "description": (
                    "Federal and state tax preparation, Not-for-Profit Form 990 filings, and "
                    "proactive tax planning strategies. We ensure Tribal enterprises and public "
                    "sector entities remain fully compliant while minimizing tax exposure."
                ),
                "link": "/services/income-tax/",
                "order": 5,
            },
            {
                "icon": "fas fa-shield-alt",
                "title": "IT Security & Cyber Audit",
                "description": (
                    "End-to-end cybersecurity assessments, penetration testing, and IT security "
                    "audits designed for government networks and Tribal gaming systems. We identify "
                    "vulnerabilities and deliver actionable remediation roadmaps."
                ),
                "link": "/services/cyber-security/",
                "order": 6,
            },
        ]

        for svc in services:
            obj, created = Service.objects.get_or_create(
                title=svc["title"],
                defaults={
                    "icon": svc["icon"],
                    "description": svc["description"],
                    "link": svc["link"],
                    "order": svc["order"],
                    "is_active": True,
                },
            )
            self._log(created, f"Service: {svc['title']}")

    # ──────────────────────────────────────────────────────────────────────────
    def _seed_why_choose(self):
        if WhyChooseSection.objects.exists():
            self.stdout.write(self.style.WARNING("WhyChooseSection already exists — skipping."))
            return

        WhyChooseSection.objects.create(
            subtitle="Why Choose Us?",
            title="Why Harshwal & Company LLP?",
            description=(
                "We are more than auditors — we are trusted partners committed to the financial "
                "health and regulatory compliance of the governments and communities we serve."
            ),
            point1_title="Exclusive Government Focus",
            point1_text=(
                "Unlike general-practice CPA firms, we work exclusively with government agencies, "
                "Tribal Nations, and public sector organizations. This singular focus means our "
                "team understands your unique regulatory requirements inside and out."
            ),
            point2_title="Deep Tribal Nation Expertise",
            point2_text=(
                "With decades of combined experience serving Tribal gaming enterprises, "
                "Indian Health Service programs, and Tribal housing authorities, we bring "
                "specialized knowledge that generalist firms simply cannot match."
            ),
            point3_title="CPA-Led Engagement Teams",
            point3_text=(
                "Every client engagement is led by a licensed Certified Public Accountant. "
                "You receive senior-level attention and expert guidance throughout the entire "
                "audit or advisory process — not just at the final report stage."
            ),
            point4_title="Comprehensive Service Suite",
            point4_text=(
                "From financial statement audits and Single Audit compliance to Virtual CFO "
                "services and IT security assessments, we offer a full spectrum of CPA and "
                "advisory services under one roof — reducing your vendor complexity."
            ),
            button_text="Learn More About Us",
            button_link="/about/",
        )
        self.stdout.write(self.style.SUCCESS("Created: WhyChooseSection"))

    # ──────────────────────────────────────────────────────────────────────────
    def _seed_blogs(self):
        posts = [
            {
                "title": "Understanding Single Audit Requirements for Tribal Governments in 2026",
                "category": "audit",
                "author": "Harshwal & Company LLP",
                "description": (
                    "Federal expenditure thresholds, major program determination, and Type A/B "
                    "program classification have significant implications for Tribal governments "
                    "receiving federal awards. Our audit specialists break down what changed in "
                    "the latest OMB Uniform Guidance update and how Tribal entities should prepare."
                ),
                "link": "",
            },
            {
                "title": "GASB Statement No. 100: Accounting Changes & Error Corrections Explained",
                "category": "accounting",
                "author": "Harshwal & Company LLP",
                "description": (
                    "GASB 100 introduces revised guidance on how government entities report "
                    "accounting changes and correct prior-period errors. We outline the key "
                    "disclosure requirements, retroactive versus prospective application rules, "
                    "and what finance officers need to do before fiscal year-end."
                ),
                "link": "",
            },
            {
                "title": "Cybersecurity Risks Facing Tribal Gaming Operations: 2026 Threat Landscape",
                "category": "cybersecurity",
                "author": "Harshwal & Company LLP",
                "description": (
                    "Ransomware attacks targeting casino management systems and player tracking "
                    "databases are surging. Our IT security team reviews the top five threat "
                    "vectors impacting Tribal gaming operations and the proactive controls your "
                    "team should implement today to stay ahead of emerging risks."
                ),
                "link": "",
            },
        ]

        for post in posts:
            obj, created = BlogPost.objects.get_or_create(
                title=post["title"],
                defaults={
                    "category": post["category"],
                    "author": post["author"],
                    "description": post["description"],
                    "link": post["link"],
                    "is_active": True,
                },
            )
            self._log(created, f"BlogPost: {post['title'][:60]}...")

    # ──────────────────────────────────────────────────────────────────────────
    def _log(self, created: bool, label: str):
        if created:
            self.stdout.write(self.style.SUCCESS(f"Created: {label}"))
        else:
            self.stdout.write(self.style.WARNING(f"Exists:  {label}"))
