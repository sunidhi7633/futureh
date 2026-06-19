import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('dynamic_services', '0003_ckeditor_descriptions'),
    ]

    operations = [
        migrations.AlterField(
            model_name='servicerichcontent',
            name='service',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='rich_sections',
                to='dynamic_services.dynamicservice',
            ),
        ),
        migrations.AddField(
            model_name='servicerichcontent',
            name='order',
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name='servicerichcontent',
            name='media_position',
            field=models.CharField(
                choices=[('left', 'Media Left'), ('right', 'Media Right')],
                default='right',
                max_length=10,
            ),
        ),
    ]
