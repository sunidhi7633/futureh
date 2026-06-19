from __future__ import annotations

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from core.models import ServicePage


class Command(BaseCommand):
    help = "Initialize dynamic ServicePage records for all services"

    def handle(self, *args, **kwargs):
        services = [
            # Audit Services
            ("Financial Audit Services", "fas fa-clipboard-check"),
            ("Employee Benefit Plan Audit", "fas fa-users"),
            ("Governmental Audit", "fas fa-landmark"),
            ("Casino Audit Services", "fas fa-dice"),
            ("Internal Audit", "fas fa-search"),
            ("FTR Service", "fas fa-file-invoice"),
            # Accounting Services
            ("Accounting Software Implementation", "fas fa-laptop-code"),
            ("Accounts Payable & Receivable", "fas fa-exchange-alt"),
            ("General Ledger Reconstruction", "fas fa-book"),
            ("Payroll Services", "fas fa-money-bill"),
            ("Financial Accounting", "fas fa-chart-line"),
            ("Accounting Consulting", "fas fa-handshake"),
            # Tax Services
            ("Income Tax", "fas fa-dollar-sign"),
            ("International Tax", "fas fa-globe"),
            ("Business & Personal Tax", "fas fa-building"),
            ("State & Local Tax", "fas fa-map-marker-alt"),
            ("Not-for-Profit Tax (990) Forms", "fas fa-heart"),
            ("Tax Accounting, Reporting & Strategies", "fas fa-chart-pie"),
            ("Tax Planning", "fas fa-calendar-alt"),
            ("Tax Preparation", "fas fa-file-alt"),
            # Outsourcing & Virtual
            ("Outsourced Accounting Services", "fas fa-users-cog"),
            ("Outsourced Bookkeeping Services", "fas fa-calculator"),
            ("Outsourced Tax Preparation", "fas fa-file-invoice-dollar"),
            ("Outsourced Audit Support Service", "fas fa-clipboard-list"),
            ("Virtual Audit", "fas fa-video"),
            ("Virtual CFO Services", "fas fa-chart-line"),
            ("Virtual Business Manager Services", "fas fa-briefcase"),
            ("Virtual Financial Controller", "fas fa-chart-pie"),
            ("Virtual Bookkeeping", "fas fa-book"),
            # Cybersecurity
            ("Cyber Security", "fas fa-shield-alt"),
            ("Penetration Testing", "fas fa-bug"),
            ("Web Vulnerabilities", "fas fa-globe"),
            ("Network Defense Audit", "fas fa-network-wired"),
            ("IT Security Audit", "fas fa-shield-virus"),
            ("Encryption", "fas fa-lock"),
            ("Cloud Security", "fas fa-cloud"),
            ("User Education", "fas fa-graduation-cap"),
            ("Disaster Recovery", "fas fa-database"),
            # Information Technology
            ("Information Technology", "fas fa-microchip"),
            ("Information System Audit", "fas fa-desktop"),
            ("Security", "fas fa-lock"),
            ("Audit Preparation", "fas fa-clipboard"),
            ("Human Resource (HR) Consulting", "fas fa-users"),
            ("Accounting Policies", "fas fa-file-alt"),
            # Software
            ("Sage Intacct", "fas fa-cloud-upload-alt"),
            ("Indirect Cost Automation", "fas fa-robot"),
            ("Sylogist", "fas fa-database"),
        ]

        created_count = 0
        for name, icon in services:
            obj, created = ServicePage.objects.get_or_create(
                name=name,
                defaults={
                    "slug": slugify(name),
                    "icon": icon,
                    "is_active": True,
                    "hero_title": name,
                    "hero_subtitle": f"Professional {name.lower()} solutions from Harshwal & Company LLP",
                    "features_title": "Key Features",
                    "benefits_title": "Benefits",
                    "why_choose_title": "Why Choose Us",
                    "cta_title": f"Get Started with {name}",
                    "cta_description": "Contact our experts to learn more about our services.",
                },
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f"Created: {obj.name}"))
            else:
                self.stdout.write(self.style.WARNING(f"Exists: {obj.name}"))

        self.stdout.write(self.style.SUCCESS(f"Done. Created {created_count} service pages."))

