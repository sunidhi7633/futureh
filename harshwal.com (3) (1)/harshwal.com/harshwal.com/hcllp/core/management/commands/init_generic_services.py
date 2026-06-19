from __future__ import annotations

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from core.models import GenericServicePage


class Command(BaseCommand):
    help = "Initialize GenericServicePage records for remaining legacy services"

    def handle(self, *args, **kwargs):
        services = [
            # Audit Services (remaining)
            ("Governmental Audit", "audit", "fas fa-landmark", "government-audit"),
            ("Casino Audit Services", "audit", "fas fa-dice", "casino-audit"),
            ("Internal Audit", "audit", "fas fa-search"),
            ("FTR Service", "audit", "fas fa-file-invoice"),
            # Accounting Services (remaining)
            ("Accounting Software Implementation", "accounting", "fas fa-laptop-code"),
            ("Accounts Payable & Receivable", "accounting", "fas fa-exchange-alt"),
            ("General Ledger Reconstruction", "accounting", "fas fa-book"),
            ("Payroll Services", "accounting", "fas fa-money-bill"),
            ("Financial Accounting", "accounting", "fas fa-chart-line"),
            # Tax Services (remaining)
            ("Income Tax", "tax", "fas fa-dollar-sign"),
            ("International Tax", "tax", "fas fa-globe"),
            ("Business & Personal Tax", "tax", "fas fa-building"),
            ("State & Local Tax", "tax", "fas fa-map-marker-alt"),
            ("Not-for-Profit Tax (990)", "tax", "fas fa-heart"),
            ("Tax Accounting, Reporting & Strategies", "tax", "fas fa-chart-pie"),
            ("Tax Planning", "tax", "fas fa-calendar-alt"),
            # Outsourcing Services (remaining)
            ("Outsourced Accounting", "outsourcing", "fas fa-users-cog"),
            ("Outsourced Bookkeeping", "outsourcing", "fas fa-calculator"),
            ("Outsourced Tax Preparation", "outsourcing", "fas fa-file-invoice-dollar"),
            ("Outsourced Audit Support", "outsourcing", "fas fa-clipboard-list"),
            # Cybersecurity (remaining)
            ("Penetration Testing", "cybersecurity", "fas fa-bug"),
            ("Web Vulnerabilities", "cybersecurity", "fas fa-globe"),
            ("Network Defense Audit", "cybersecurity", "fas fa-network-wired"),
            ("Encryption", "cybersecurity", "fas fa-lock"),
            ("Cloud Security", "cybersecurity", "fas fa-cloud"),
            ("User Education", "cybersecurity", "fas fa-graduation-cap"),
            ("Disaster Recovery", "cybersecurity", "fas fa-database"),
            # IT / Consulting (remaining)
            ("Information System Audit", "it", "fas fa-desktop"),
            ("Audit Preparation", "consulting", "fas fa-clipboard"),
            ("Human Resource (HR) Consulting", "consulting", "fas fa-users", "hr-consulting"),
            ("Accounting Policies", "consulting", "fas fa-file-alt"),
        ]

        created_count = 0
        for row in services:
            name = row[0]
            category = row[1]
            icon = row[2]
            forced_slug = row[3] if len(row) > 3 else None
            obj, created = GenericServicePage.objects.get_or_create(
                service_name=name,
                defaults={
                    "slug": forced_slug or slugify(name),
                    "category": category,
                    "icon": icon,
                    "is_active": True,
                    "hero_title": name,
                    "hero_subtitle": f"Professional {name.lower()} services from Harshwal & Company LLP",
                    "hero_tagline": "Harshwal & Company LLP",
                    "main_content": f"<p>Welcome to our {name} services page.</p>",
                    "cta_title": f"Get Started with {name}",
                    "cta_description": "Contact our experts to learn more about our services.",
                },
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f"Created: {obj.service_name}"))
            else:
                if forced_slug and obj.slug != forced_slug:
                    obj.slug = forced_slug
                    obj.save(update_fields=["slug", "updated_at"])
                self.stdout.write(self.style.WARNING(f"Exists: {obj.service_name}"))

        self.stdout.write(self.style.SUCCESS(f"Done. Created {created_count} generic services."))

