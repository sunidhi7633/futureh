from django.db import migrations


def fix_title_spacing(apps, schema_editor):
    AboutSection = apps.get_model("core", "AboutSection")
    WhyChooseSection = apps.get_model("core", "WhyChooseSection")

    narrow_nobreak_space = " "

    for obj in AboutSection.objects.all():
        updated = obj.title.replace(narrow_nobreak_space, " ")
        if updated != obj.title:
            obj.title = updated
            obj.save()

    for obj in WhyChooseSection.objects.all():
        updated = obj.title.replace(narrow_nobreak_space, " ")
        if updated != obj.title:
            obj.title = updated
            obj.save()


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0042_fix_title_spacing"),
    ]

    operations = [
        migrations.RunPython(fix_title_spacing, migrations.RunPython.noop),
    ]
