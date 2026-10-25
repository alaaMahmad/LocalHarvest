from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("farms", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="produce", name="image_attribution",
            field=models.CharField(blank=True, max_length=255),
        ),
        migrations.AddField(
            model_name="produce", name="image_license",
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name="produce", name="image_source_url",
            field=models.URLField(blank=True, max_length=500),
        ),
    ]
