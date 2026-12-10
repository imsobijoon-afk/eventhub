import uuid

from django.conf import settings
from django.db import models
from django.urls import reverse


class Registration(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "تأیید شده"
        CANCELLED = "cancelled", "لغو شده"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="registrations")
    event = models.ForeignKey("events.Event", on_delete=models.CASCADE, related_name="registrations")
    status = models.CharField("وضعیت", max_length=10, choices=Status.choices, default=Status.CONFIRMED, db_index=True)
    token = models.UUIDField("کد بلیت", default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField("زمان ثبت‌نام", auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    checked_in_at = models.DateTimeField("زمان حضور", null=True, blank=True)

    class Meta:
        verbose_name = "ثبت‌نام"
        verbose_name_plural = "ثبت‌نام‌ها"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "event"], name="unique_registration_per_user_event"),
        ]

    def __str__(self):
        return f"{self.user} → {self.event}"

    @property
    def is_confirmed(self):
        return self.status == self.Status.CONFIRMED

    def get_ticket_url(self):
        return reverse("registrations:ticket", args=[self.token])

