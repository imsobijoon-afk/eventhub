from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("support", "0001_initial")]

    operations = [
        migrations.AlterField(
            model_name="supportticket",
            name="status",
            field=models.CharField(choices=[("open", "در انتظار پاسخ"), ("answered", "پاسخ داده شده"), ("closed", "بسته شده")], default="open", max_length=10, verbose_name="وضعیت"),
        ),
        migrations.AddField(
            model_name="supportticket",
            name="reply",
            field=models.TextField(blank=True, default="", verbose_name="پاسخ پشتیبانی"),
        ),
    ]
