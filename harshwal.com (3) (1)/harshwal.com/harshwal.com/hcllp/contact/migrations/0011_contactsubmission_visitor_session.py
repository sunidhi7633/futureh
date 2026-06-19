from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('contact', '0010_alter_contactpagesettings_notification_email'),
        ('core', '0055_visitorsession_visitorlog_session'),
    ]

    operations = [
        migrations.AddField(
            model_name='contactsubmission',
            name='visitor_session',
            field=models.ForeignKey(
                blank=True, null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='contact_submissions',
                to='core.visitorsession',
            ),
        ),
    ]
