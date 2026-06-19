"""Data migration — seed Sample homepage UI models from the JSON fallback file.

Only seeds rows when the destination table is empty so the migration is safe
to re-run on environments that already have admin-edited content.
"""

import json
import os

from django.db import migrations


def _load_json(apps_dir: str) -> dict:
    """Load `core/data/homepage_data.json` regardless of CWD."""
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(here, "data", "homepage_data.json")
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def seed_forwards(apps, schema_editor):
    data = _load_json(apps)
    if not data:
        return

    # ── Hero slides ────────────────────────────────────────────────
    SampleHeroSlide = apps.get_model("core", "SampleHeroSlide")
    if not SampleHeroSlide.objects.exists():
        for idx, slide in enumerate(data.get("slides", []) or []):
            SampleHeroSlide.objects.create(
                category=slide.get("category", "") or "",
                title=slide.get("title", "") or "",
                tagline=slide.get("tagline", "") or "",
                description=slide.get("description", "") or "",
                button_text=slide.get("button_text", "") or "",
                button_link=slide.get("button_link", "") or "",
                button2_text=slide.get("button2_text", "") or "",
                button2_link=slide.get("button2_link", "") or "",
                gradient_start=slide.get("gradient_start", "#0d1b2a"),
                gradient_end=slide.get("gradient_end", "#1a3a5c"),
                order=idx,
                is_active=True,
            )

    # ── Stats ──────────────────────────────────────────────────────
    SampleStat = apps.get_model("core", "SampleStat")
    if not SampleStat.objects.exists():
        for idx, stat in enumerate(data.get("stats", []) or []):
            SampleStat.objects.create(
                number=stat.get("number", "") or "",
                label=stat.get("label", "") or "",
                order=idx,
                is_active=True,
            )

    # ── About / Value section ──────────────────────────────────────
    SampleAboutSection = apps.get_model("core", "SampleAboutSection")
    about = data.get("about") or {}
    if about and not SampleAboutSection.objects.exists():
        SampleAboutSection.objects.create(
            subtitle=about.get("subtitle", "") or "",
            title=about.get("title", "") or "",
            subheading=about.get("subheading", "") or "",
            description=about.get("description", "") or "",
            feature1_title=about.get("feature1_title", "") or "",
            feature1_text=about.get("feature1_text", "") or "",
            feature2_title=about.get("feature2_title", "") or "",
            feature2_text=about.get("feature2_text", "") or "",
            button_text=about.get("button_text", "") or "",
            button_link=about.get("button_link", "") or "",
            badge_number=about.get("badge_number", "") or "",
            badge_text=about.get("badge_text", "") or "",
        )

    # ── Services section header ────────────────────────────────────
    SampleServiceSection = apps.get_model("core", "SampleServiceSection")
    svc_section = data.get("service_section") or {}
    if svc_section and not SampleServiceSection.objects.exists():
        SampleServiceSection.objects.create(
            subtitle=svc_section.get("subtitle", "Our Services") or "Our Services",
            title=svc_section.get("title", "Our Services") or "Our Services",
            subheading=svc_section.get("subheading", "") or "",
            cta_text=svc_section.get("cta_text", "") or "",
            cta_email=svc_section.get("cta_email", "") or "",
        )

    # ── Service cards ──────────────────────────────────────────────
    SampleService = apps.get_model("core", "SampleService")
    if not SampleService.objects.exists():
        for idx, svc in enumerate(data.get("services", []) or []):
            details_list = svc.get("details") or []
            if isinstance(details_list, list):
                details_text = "\n".join(str(item) for item in details_list)
            else:
                details_text = str(details_list)
            SampleService.objects.create(
                icon=svc.get("icon", "fas fa-clipboard-check") or "fas fa-clipboard-check",
                title=svc.get("title", "") or "",
                tagline=svc.get("tagline", "") or "",
                description=svc.get("description", "") or "",
                details=details_text,
                link=svc.get("link", "#") or "#",
                order=idx,
                is_active=True,
            )

    # ── Why Choose Us ──────────────────────────────────────────────
    SampleWhyChooseSection = apps.get_model("core", "SampleWhyChooseSection")
    wc = data.get("why_choose") or {}
    if wc and not SampleWhyChooseSection.objects.exists():
        SampleWhyChooseSection.objects.create(
            subtitle=wc.get("subtitle", "Why Choose Us") or "Why Choose Us",
            title=wc.get("title", "") or "",
            description=wc.get("description", "") or "",
            point1_title=wc.get("point1_title", "") or "",
            point1_text=wc.get("point1_text", "") or "",
            point2_title=wc.get("point2_title", "") or "",
            point2_text=wc.get("point2_text", "") or "",
            point3_title=wc.get("point3_title", "") or "",
            point3_text=wc.get("point3_text", "") or "",
            point4_title=wc.get("point4_title", "") or "",
            point4_text=wc.get("point4_text", "") or "",
            cta_text=wc.get("cta_text", "") or "",
            cta_email=wc.get("cta_email", "") or "",
            button_text=wc.get("button_text", "") or "",
            button_link=wc.get("button_link", "") or "",
        )

    # ── Blog section header ────────────────────────────────────────
    SampleBlogSection = apps.get_model("core", "SampleBlogSection")
    bs = data.get("blog_section") or {}
    if bs and not SampleBlogSection.objects.exists():
        SampleBlogSection.objects.create(
            subtitle=bs.get("subtitle", "Insights & Best Practices") or "Insights & Best Practices",
            title=bs.get("title", "Insights & Best Practices") or "Insights & Best Practices",
            description=bs.get("description", "") or "",
            cta_text=bs.get("cta_text", "") or "",
            button_text=bs.get("button_text", "") or "",
            button_link=bs.get("button_link", "/contact/") or "/contact/",
        )

    # ── Blog cards ─────────────────────────────────────────────────
    SampleBlogPost = apps.get_model("core", "SampleBlogPost")
    valid_categories = {"accounting", "audit", "tax", "technology", "cybersecurity", "consulting", "government", "news"}
    if not SampleBlogPost.objects.exists():
        for idx, blog in enumerate(data.get("blogs", []) or []):
            category = (blog.get("category", "accounting") or "accounting").lower()
            if category not in valid_categories:
                category = "accounting"
            SampleBlogPost.objects.create(
                title=blog.get("title", "") or "",
                category=category,
                author=blog.get("author", "Harshwal & Company LLP") or "Harshwal & Company LLP",
                description=blog.get("description", "") or "",
                link=blog.get("link", "") or "",
                order=idx,
                is_active=True,
            )

    # ── Final CTA section ──────────────────────────────────────────
    SampleCTASection = apps.get_model("core", "SampleCTASection")
    cta = data.get("cta_section") or {}
    if cta and not SampleCTASection.objects.exists():
        SampleCTASection.objects.create(
            heading=cta.get("heading", "") or "",
            subheading=cta.get("subheading", "") or "",
            button1_text=cta.get("button1_text", "Schedule a Consultation") or "Schedule a Consultation",
            button1_link=cta.get("button1_link", "/contact/?form=rfp") or "/contact/?form=rfp",
            button2_text=cta.get("button2_text", "Contact Us Today") or "Contact Us Today",
            button2_link=cta.get("button2_link", "mailto:info@harshwal.com") or "mailto:info@harshwal.com",
        )

    # ── Site setting ───────────────────────────────────────────────
    SampleSiteSetting = apps.get_model("core", "SampleSiteSetting")
    site = data.get("site") or {}
    if site and not SampleSiteSetting.objects.exists():
        SampleSiteSetting.objects.create(
            footer_year=site.get("footer_year", "2026") or "2026",
        )


def seed_backwards(apps, schema_editor):
    """Reverse — wipe all Sample* rows so the migration is reversible."""
    for model_name in (
        "SampleHeroSlide",
        "SampleStat",
        "SampleAboutSection",
        "SampleServiceSection",
        "SampleService",
        "SampleWhyChooseSection",
        "SampleBlogSection",
        "SampleBlogPost",
        "SampleCTASection",
        "SampleSiteSetting",
    ):
        Model = apps.get_model("core", model_name)
        Model.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0047_sample_homepage_models"),
    ]

    operations = [
        migrations.RunPython(seed_forwards, seed_backwards),
    ]
