from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("analyzer", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="instagrampage",
            name="identity_verified",
            field=models.BooleanField(default=False),
        ),
    ]