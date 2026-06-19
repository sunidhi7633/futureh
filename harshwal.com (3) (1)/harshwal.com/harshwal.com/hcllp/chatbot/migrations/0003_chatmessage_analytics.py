from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('chatbot', '0002_chatlead'),
    ]

    operations = [
        migrations.AddField(
            model_name='chatmessage',
            name='detected_service',
            field=models.CharField(blank=True, default='', max_length=50),
        ),
        migrations.AddField(
            model_name='chatmessage',
            name='page_context',
            field=models.CharField(blank=True, default='', max_length=500),
        ),
    ]
