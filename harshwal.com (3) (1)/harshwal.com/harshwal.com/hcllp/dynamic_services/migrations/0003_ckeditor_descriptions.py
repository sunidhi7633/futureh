from django.db import migrations
from ckeditor_uploader.fields import RichTextUploadingField


class Migration(migrations.Migration):

    dependencies = [
        ('dynamic_services', '0002_servicerichcontent_add_title_subtitle_media'),
    ]

    operations = [
        migrations.AlterField(
            model_name='servicecontentsection',
            name='description',
            field=RichTextUploadingField(blank=True, config_name='news_body'),
        ),
        migrations.AlterField(
            model_name='serviceslideritem',
            name='description',
            field=RichTextUploadingField(blank=True, config_name='news_body'),
        ),
    ]
