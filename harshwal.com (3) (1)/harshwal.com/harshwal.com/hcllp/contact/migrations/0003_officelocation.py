from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('contact', '0002_contactpagesettings_hero_media_type_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='OfficeLocation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(help_text='Office name or area, e.g. "Los Angeles Office"', max_length=200)),
                ('address', models.TextField(help_text='Full mailing address')),
                ('phone', models.CharField(blank=True, max_length=40)),
                ('opening_hours', models.CharField(blank=True, help_text='e.g. Mon–Fri: 9:00 AM', max_length=120)),
                ('closing_hours', models.CharField(blank=True, help_text='e.g. 5:30 PM', max_length=120)),
                ('media_type', models.CharField(choices=[('none', 'No Media'), ('image', 'Image'), ('video_file', 'Video File (MP4)'), ('video_url', 'Video Embed URL')], default='none', max_length=12)),
                ('image', models.ImageField(blank=True, null=True, upload_to='contact/offices/')),
                ('video_url', models.URLField(blank=True, help_text='YouTube / Vimeo embed URL')),
                ('video_file', models.FileField(blank=True, null=True, upload_to='contact/offices/videos/')),
                ('map_url', models.URLField(blank=True, help_text='Google Maps share URL — opens on "View on Map" click')),
                ('map_embed_url', models.URLField(blank=True, help_text='Google Maps embed URL (from Share → Embed a map)')),
                ('order', models.PositiveSmallIntegerField(default=0)),
                ('is_active', models.BooleanField(default=True)),
            ],
            options={
                'verbose_name': 'Office Location',
                'verbose_name_plural': 'Office Locations',
                'ordering': ['order', 'pk'],
            },
        ),
    ]
