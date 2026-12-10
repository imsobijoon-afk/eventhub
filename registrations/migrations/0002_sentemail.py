
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("registrations", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="SentEmail",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("to", models.CharField(max_length=254, verbose_name="گیرنده")),
                ("subject", models.CharField(max_length=255, verbose_name="موضوع")),
                ("body", models.TextField(verbose_name="متن")),
                (
                    "created_at",
                    models.DateTimeField(auto_now_add=True, verbose_name="زمان ارسال"),
                ),
            ],
            options={
                "verbose_name": "ایمیل ارسالی",
                "verbose_name_plural": "ایمیل\u200cهای ارسالی",
                "ordering": ["-created_at"],
            },
        ),
    ]
