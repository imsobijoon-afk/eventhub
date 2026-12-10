from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Category(models.Model):
    name = models.CharField("نام دسته", max_length=60, unique=True)

    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Event(models.Model):
    class Kind(models.TextChoices):
        WORKSHOP = "workshop", "کارگاه"
        COURSE = "course", "دوره آموزشی"
        SEMINAR = "seminar", "سمینار"
        WEBINAR = "webinar", "وبینار"

    class Status(models.TextChoices):
        ACTIVE = "active", "فعال"
        CANCELLED = "cancelled", "لغو شده"
        FULL = "full", "تکمیل ظرفیت"

    title = models.CharField("عنوان", max_length=200)
    description = models.TextField("توضیحات")
    category = models.ForeignKey(
        Category, verbose_name="دسته‌بندی", null=True, blank=True, on_delete=models.SET_NULL, related_name="events"
    )
    kind = models.CharField("نوع", max_length=10, choices=Kind.choices, default=Kind.WORKSHOP)
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="برگزارکننده", on_delete=models.CASCADE, related_name="organized_events"
    )
    location = models.CharField("مکان برگزاری", max_length=255)
    start_at = models.DateTimeField("شروع")
    end_at = models.DateTimeField("پایان")
    capacity = models.PositiveIntegerField("ظرفیت", validators=[MinValueValidator(1)])
    price = models.PositiveIntegerField("هزینه (تومان)", default=0, help_text="۰ یعنی رایگان")
    poster = models.ImageField("پوستر", upload_to="posters/", blank=True)
    status = models.CharField("وضعیت", max_length=10, choices=Status.choices, default=Status.ACTIVE, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "رویداد"
        verbose_name_plural = "رویدادها"
        ordering = ["start_at"]
        indexes = [models.Index(fields=["start_at"])]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("events:detail", args=[self.pk])

    def count_confirmed(self):
        return self.registrations.filter(status="confirmed").count()

    @property
    def registered_count(self):
        cached = getattr(self, "reg_count", None)
        return cached if cached is not None else self.count_confirmed()

    @property
    def seats_left(self):
        return max(self.capacity - self.registered_count, 0)

    @property
    def fill_percent(self):
        return min(100, round(self.registered_count * 100 / self.capacity)) if self.capacity else 0

    @property
    def is_full(self):
        return self.registered_count >= self.capacity

    @property
    def is_past(self):
        return self.end_at < timezone.now()

    @property
    def is_cancelled(self):
        return self.status == self.Status.CANCELLED

    def sync_status(self):
        if self.status == self.Status.CANCELLED:
            return
        new_status = self.Status.FULL if self.count_confirmed() >= self.capacity else self.Status.ACTIVE
        if new_status != self.status:
            self.status = new_status
            self.save(update_fields=["status", "updated_at"])


class Like(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="likes")
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "علاقه‌مندی"
        verbose_name_plural = "علاقه‌مندی‌ها"
        constraints = [models.UniqueConstraint(fields=["user", "event"], name="unique_like_per_user_event")]

    def __str__(self):
        return f"{self.user} ♥ {self.event}"


class Comment(models.Model):

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments")
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.CASCADE, related_name="replies")
    body = models.TextField("متن", max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "نظر"
        verbose_name_plural = "نظرات"
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.user}: {self.body[:30]}"
