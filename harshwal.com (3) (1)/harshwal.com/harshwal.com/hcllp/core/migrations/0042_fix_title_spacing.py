from django.db import migrations


def fix_title_spacing(apps, schema_editor):
    AboutSection = apps.get_model('core', 'AboutSection')
    WhyChooseSection = apps.get_model('core', 'WhyChooseSection')

    for obj in AboutSection.objects.all():
        updated = obj.title.replace('LLPHelp', 'LLP Help')
        if updated != obj.title:
            obj.title = updated
            obj.save()

    for obj in WhyChooseSection.objects.all():
        updated = obj.title.replace('WhyHarshwal', 'Why Harshwal')
        if updated != obj.title:
            obj.title = updated
            obj.save()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0041_update_footer_year_to_2026'),
    ]

    operations = [
        migrations.RunPython(fix_title_spacing, migrations.RunPython.noop),
    ]
