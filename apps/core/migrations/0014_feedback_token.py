import uuid

from django.db import migrations, models


def populate_tokens(apps, schema_editor):
    Feedback = apps.get_model("core", "Feedback")
    feedback_items = Feedback.objects.using(schema_editor.connection.alias)
    for feedback in feedback_items.filter(token__isnull=True):
        feedback.token = uuid.uuid4()
        feedback.save(update_fields=["token"])


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0013_remove_contentpage_table_of_contents"),
    ]

    operations = [
        migrations.AddField(
            model_name="feedback",
            name="token",
            field=models.UUIDField(null=True, editable=False),
        ),
        migrations.RunPython(populate_tokens, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="feedback",
            name="token",
            field=models.UUIDField(default=uuid.uuid4, unique=True, editable=False),
        ),
    ]
