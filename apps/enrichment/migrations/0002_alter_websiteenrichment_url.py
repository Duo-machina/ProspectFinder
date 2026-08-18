from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('enrichment', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='websiteenrichment',
            name='url',
            field=models.URLField(max_length=2000),
        ),
    ]
