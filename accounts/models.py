from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "مدیر"
        ORGANIZER = "organizer", "برگزارکننده"
        ATTENDEE = "attendee", "شرکت‌کننده"

    email = models.EmailField("ایمیل", unique=True)
    role = models.CharField("نقش", max_length=12, choices=Role.choices, default=Role.ATTENDEE)
    phone = models.CharField(
        "شماره موبایل",
        max_length=11,
        blank=True,
        validators=[RegexValidator(r"^09\d{9}$", "شماره موبایل باید ۱۱ رقم و با ۰۹ شروع شود.")],
    )

    class Meta:
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.Role.ADMIN
        super().save(*args, **kwargs)

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN or self.is_superuser

    @property
    def is_organizer_role(self):
        return self.role == self.Role.ORGANIZER or self.is_admin_role

    def has_role(self, *roles):
        if self.is_admin_role:
            return True
        return self.role in roles

    @property
    def display_name(self):
        return self.get_full_name().strip() or self.username

    def __str__(self):
        return self.display_name
