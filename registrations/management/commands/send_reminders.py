from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from registrations import emails
from registrations.models import Registration


class Command(BaseCommand):
    help = "ایمیل یادآوری برای رویدادهایی که ۲۴ ساعت آینده شروع می‌شوند (با cron اجرا کنید)."

    def handle(self, *args, **options):
        now = timezone.now()
        regs = Registration.objects.filter(
            status=Registration.Status.CONFIRMED,
            event__start_at__gte=now,
            event__start_at__lte=now + timedelta(hours=24),
        ).exclude(event__status="cancelled").select_related("user", "event")
        n = 0
        for reg in regs:
            emails.send_reminder(reg)
            n += 1
        self.stdout.write(self.style.SUCCESS(f"{n} یادآوری ارسال شد."))
