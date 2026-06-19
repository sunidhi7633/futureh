from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('team', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='teambottomgriditem',
            name='icon',
            field=models.CharField(
                blank=True,
                default='fas fa-star',
                help_text="Font Awesome class e.g. 'fas fa-hand-peace'",
                max_length=80,
            ),
        ),
        migrations.CreateModel(
            name='DriveSectionSettings',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('section_title', models.CharField(default='What Drives Us', max_length=200)),
                ('section_subtitle', models.CharField(blank=True, default='Our core values that shape everything we do', max_length=300)),
                ('cta_heading', models.CharField(default='Interested in joining the team?', max_length=200)),
                ('cta_text', models.TextField(blank=True, default="We're looking for people with integrity and a passion for excellence. If that resonates with you, we'd love to hear from you.")),
                ('cta_button_label', models.CharField(default='Explore Careers', max_length=100)),
                ('cta_button_link', models.CharField(default='/careers/', max_length=200)),
            ],
            options={
                'verbose_name': 'Drive Section Settings',
                'verbose_name_plural': 'Drive Section Settings',
            },
        ),
    ]
