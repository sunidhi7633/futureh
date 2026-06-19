from django.core.management.base import BaseCommand
from dynamic_services.models import DynamicService

SERVICE_LIST = [
    (0,  "Financial Audit Services",          "financial-audit"),
    (1,  "Employee Benefit Plan Audit",        "employee-benefit-plan-audit"),
    (2,  "Governmental Audit",                 "government-audit"),
    (3,  "Casino Audit Services",              "casino-audit"),
    (4,  "Internal Audit",                     "internal-audit"),
    (5,  "FTR Service",                        "ftr-service"),
    (6,  "Accounting Software Implementation", "accounting-software-implementation"),
    (7,  "Accounts Payable & Receivable",      "accounts-payable-receivable"),
    (8,  "General Ledger Reconstruction",      "general-ledger-reconstruction"),
    (9,  "Payroll Services",                   "payroll-services"),
    (10, "Financial Accounting",               "financial-accounting"),
    (11, "Accounting Consulting",              "accounting-consulting"),
    (12, "Income Tax",                         "income-tax"),
    (13, "International Tax",                  "international-tax"),
    (14, "Business & Personal Tax",            "business-personal-tax"),
    (15, "State & Local Tax",                  "state-local-tax"),
    (16, "Not-for-Profit Tax (990)",           "not-for-profit-tax-990"),
    (17, "Tax Reporting & Strategies",         "tax-accounting-reporting-strategies"),
    (18, "Tax Planning",                       "tax-planning"),
    (19, "Tax Preparation",                    "tax-preparation"),
    (20, "Outsourced Accounting",              "outsourced-accounting"),
    (21, "Outsourced Bookkeeping",             "outsourced-bookkeeping"),
    (22, "Outsourced Tax Preparation",         "outsourced-tax-preparation"),
    (23, "Outsourced Audit Support",           "outsourced-audit-support"),
    (24, "Virtual Audit",                      "virtual-audit"),
    (25, "Virtual CFO",                        "virtual-cfo"),
    (26, "Virtual Business Manager",           "virtual-business-manager"),
    (27, "Virtual Financial Controller",       "virtual-financial-controller"),
    (28, "Virtual Bookkeeping",                "virtual-bookkeeping"),
    (29, "Cyber Security",                     "cyber-security"),
    (30, "Penetration Testing",                "penetration-testing"),
    (31, "Web Vulnerabilities",                "web-vulnerabilities"),
    (32, "Network Defense Audit",              "network-defense-audit"),
    (33, "IT Security Audit",                  "it-security-audit"),
    (34, "Encryption",                         "encryption"),
    (35, "Cloud Security",                     "cloud-security"),
    (36, "User Education",                     "user-education"),
    (37, "Disaster Recovery",                  "disaster-recovery"),
    (38, "Information Technology",             "information-technology"),
    (39, "Information System Audit",           "information-system-audit"),
    (40, "Security",                           "security"),
    (41, "Sage Intacct",                       "sage-intacct"),
    (42, "Indirect Cost Automation",           "indirect-cost-automation"),
    (43, "Sylogist",                           "sylogist"),
]


class Command(BaseCommand):
    help = 'Seed all 44 services into DynamicService model'

    def handle(self, *args, **options):
        created = 0
        skipped = 0
        for order, name, slug in SERVICE_LIST:
            obj, was_created = DynamicService.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'order': order, 'is_active': True}
            )
            if was_created:
                created += 1
                self.stdout.write(self.style.SUCCESS(f'  Created: {name}'))
            else:
                skipped += 1
        self.stdout.write(self.style.SUCCESS(
            f'\nDone. Created {created} services, skipped {skipped} existing.'
        ))
