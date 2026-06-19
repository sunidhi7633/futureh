from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('dynamic_services', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='servicerichcontent',
            name='title',
            field=models.CharField(blank=True, max_length=300),
        ),
        migrations.AddField(
            model_name='servicerichcontent',
            name='subtitle',
            field=models.CharField(blank=True, max_length=400),
        ),
        migrations.AddField(
            model_name='servicerichcontent',
            name='media_type',
            field=models.CharField(
                blank=True,
                choices=[('none', 'No Media'), ('image', 'Image'), ('video_url', 'Video URL'), ('video_file', 'Video File')],
                default='none',
                max_length=15,
            ),
        ),
        migrations.AddField(
            model_name='servicerichcontent',
            name='image',
            field=models.ImageField(blank=True, null=True, upload_to='services/rich/'),
        ),
        migrations.AddField(
            model_name='servicerichcontent',
            name='video_url',
            field=models.URLField(blank=True, help_text='YouTube embed URL e.g. https://www.youtube.com/embed/VIDEO_ID'),
        ),
        migrations.AddField(
            model_name='servicerichcontent',
            name='video_file',
            field=models.FileField(blank=True, null=True, upload_to='services/rich/videos/'),
        ),
    ]
