import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]

    operations = [
        migrations.CreateModel(
            name="SupportTicket",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("ticket_no", models.CharField(blank=True, default="", editable=False, max_length=20, unique=True, verbose_name="شماره تیکت")),
                ("name", models.CharField(max_length=120, verbose_name="نام و نام خانوادگی")),
                ("email", models.EmailField(max_length=254, verbose_name="ایمیل")),
                ("subject", models.CharField(max_length=150, verbose_name="موضوع")),
                ("message", models.TextField(verbose_name="متن پیام")),
                ("status", models.CharField(choices=[("open", "باز"), ("answered", "پاسخ داده شده"), ("closed", "بسته شده")], default="open", max_length=10, verbose_name="وضعیت")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")),
                ("user", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="support_tickets", to=settings.AUTH_USER_MODEL, verbose_name="کاربر")),
            ],
            options={"verbose_name": "تیکت پشتیبانی", "verbose_name_plural": "تیکت‌های پشتیبانی", "ordering": ["-created_at"]},
        ),
    ]
