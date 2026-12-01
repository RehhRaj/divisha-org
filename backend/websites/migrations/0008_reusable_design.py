from django.db import migrations, models
from django.core.validators import URLValidator

class Migration(migrations.Migration):
    dependencies = [("websites", "0007_storefront_content")]
    operations = [
        migrations.AddField(model_name="website", name="draft_design", field=models.CharField(max_length=20, blank=True, choices=[("action", "Action First"), ("editorial", "Brand Editorial")])),
        migrations.AddField(model_name="website", name="published_design", field=models.CharField(max_length=20, blank=True, editable=False)),
        migrations.AddField(model_name="website", name="draft_cards", field=models.JSONField(default=list, blank=True)),
        migrations.AddField(model_name="website", name="published_cards", field=models.JSONField(default=list, blank=True, editable=False)),
        migrations.AddField(model_name="website", name="draft_story_image_url", field=models.URLField(max_length=500, blank=True, validators=[URLValidator(schemes=["https"])])),
        migrations.AddField(model_name="website", name="published_story_image_url", field=models.URLField(max_length=500, blank=True, editable=False)),
    ]
