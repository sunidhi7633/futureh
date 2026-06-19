import ckeditor_uploader.fields
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('industries', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='IndustryProduct',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('media_type', models.CharField(choices=[('image', 'Image'), ('video', 'Video (URL)')], default='image', max_length=10)),
                ('image', models.ImageField(blank=True, null=True, upload_to='industries/products/')),
                ('video_url', models.URLField(blank=True, help_text='YouTube / Vimeo embed URL')),
                ('title', models.CharField(max_length=200)),
                ('description', ckeditor_uploader.fields.RichTextUploadingField(blank=True, help_text='Product / service description')),
                ('button_text', models.CharField(blank=True, default='Learn More', max_length=100)),
                ('button_link', models.CharField(blank=True, max_length=500)),
                ('order', models.PositiveIntegerField(default=0)),
                ('industry', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='products', to='industries.industry')),
            ],
            options={
                'verbose_name': 'Industry Product',
                'verbose_name_plural': 'Industry Products',
                'ordering': ['order'],
            },
        ),
        migrations.CreateModel(
            name='IndustryFAQ',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('question', models.CharField(max_length=300)),
                ('answer', ckeditor_uploader.fields.RichTextUploadingField(help_text='Answer text (HTML supported)')),
                ('order', models.PositiveIntegerField(default=0)),
                ('industry', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='faqs', to='industries.industry')),
            ],
            options={
                'verbose_name': 'Industry FAQ',
                'verbose_name_plural': 'Industry FAQs',
                'ordering': ['order'],
            },
        ),
    ]
