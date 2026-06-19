from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='FooterPage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('page_type', models.CharField(choices=[('privacy', 'Privacy Policy'), ('terms', 'Terms of Use')], max_length=10, unique=True)),
                ('hero_title', models.CharField(default='', max_length=200)),
                ('hero_subtitle', models.TextField(blank=True)),
                ('hero_media_type', models.CharField(choices=[('none', 'No Media'), ('image', 'Image'), ('video_file', 'Video File (MP4)'), ('video_url', 'Video Embed URL')], default='none', max_length=12)),
                ('hero_image', models.ImageField(blank=True, null=True, upload_to='footer/hero/')),
                ('hero_video_url', models.URLField(blank=True)),
                ('hero_video_file', models.FileField(blank=True, null=True, upload_to='footer/hero/videos/')),
                ('hero_height', models.CharField(choices=[('100vh', 'Full Screen (100vh)'), ('70vh', 'Large (70vh)'), ('500px', 'Medium (500px)'), ('400px', 'Compact (400px)')], default='500px', max_length=20)),
            ],
            options={
                'verbose_name': 'Footer Page',
                'verbose_name_plural': 'Footer Pages',
            },
        ),
        migrations.CreateModel(
            name='FooterSection',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(blank=True, max_length=200)),
                ('description', models.TextField(blank=True)),
                ('media_type', models.CharField(choices=[('none', 'No Media'), ('image', 'Image'), ('video_file', 'Video File (MP4)'), ('video_url', 'Video Embed URL')], default='none', max_length=12)),
                ('image', models.ImageField(blank=True, null=True, upload_to='footer/sections/')),
                ('video_url', models.URLField(blank=True)),
                ('video_file', models.FileField(blank=True, null=True, upload_to='footer/sections/videos/')),
                ('media_position', models.CharField(choices=[('left', 'Media Left'), ('right', 'Media Right')], default='left', max_length=10)),
                ('order', models.PositiveSmallIntegerField(default=0)),
                ('page', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sections', to='footer.footerpage')),
            ],
            options={
                'verbose_name': 'Footer Section',
                'verbose_name_plural': 'Footer Sections',
                'ordering': ['order', 'pk'],
            },
        ),
    ]
