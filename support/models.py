from django.conf import settings
from django.db import models, transaction


class SupportTicket(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "در انتظار پاسخ"
        ANSWERED = "answered", "پاسخ داده شده"
        CLOSED = "closed", "بسته شده"

    ticket_no = models.CharField("شماره تیکت", max_length=20, unique=True, editable=False, blank=True, default="")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="کاربر", null=True, blank=True,
                             on_delete=models.SET_NULL, related_name="support_tickets")
    name = models.CharField("نام و نام خانوادگی", max_length=120)
    email = models.EmailField("ایمیل")
    subject = models.CharField("موضوع", max_length=150)
    message = models.TextField("متن پیام")
    status = models.CharField("وضعیت", max_length=10, choices=Status.choices, default=Status.OPEN)
    reply = models.TextField("پاسخ پشتیبانی", blank=True, default="")
    created_at = models.DateTimeField("تاریخ ثبت", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "تیکت پشتیبانی"
        verbose_name_plural = "تیکت‌های پشتیبانی"

    def __str__(self):
        return f"{self.ticket_no} - {self.subject}"

    def save(self, *args, **kwargs):
        if self.reply and self.status == self.Status.OPEN:  # با ثبت پاسخ، تیکت پاسخ‌داده‌شده می‌شود
            self.status = self.Status.ANSWERED
        with transaction.atomic():  # هر دو ذخیره با هم انجام می‌شوند؛ شماره‌ی ناقص در دیتابیس نمی‌ماند
            super().save(*args, **kwargs)
            if not self.ticket_no:  # شماره‌ی یکتا بعد از گرفتن شناسه‌ی ردیف ساخته می‌شود
                self.ticket_no = f"TK-{self.pk:06d}"
                super().save(update_fields=["ticket_no"])
