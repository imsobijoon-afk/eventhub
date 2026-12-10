from django.db import transaction
from django.utils import timezone

from events.models import Event

from .models import Registration

CONFIRMED, CANCELLED = Registration.Status.CONFIRMED, Registration.Status.CANCELLED


class RegistrationError(Exception):
    pass


@transaction.atomic
def register_user(user, event_id):
    event = Event.objects.select_for_update().get(pk=event_id)
    if event.status == Event.Status.CANCELLED:
        raise RegistrationError("این رویداد لغو شده است.")
    if event.end_at < timezone.now():
        raise RegistrationError("زمان این رویداد گذشته است.")
    reg = Registration.objects.filter(user=user, event=event).first()
    if reg and reg.status == CONFIRMED:
        raise RegistrationError("شما قبلاً در این رویداد ثبت‌نام کرده‌اید.")
    if event.count_confirmed() >= event.capacity:
        event.sync_status()
        raise RegistrationError("ظرفیت این رویداد تکمیل شده است.")
    if reg:
        reg.status, reg.cancelled_at, reg.checked_in_at = CONFIRMED, None, None
        reg.save(update_fields=["status", "cancelled_at", "checked_in_at"])
    else:
        reg = Registration.objects.create(user=user, event=event)
    event.sync_status()
    return reg


@transaction.atomic
def cancel_registration(user, event_id):
    event = Event.objects.select_for_update().get(pk=event_id)
    reg = Registration.objects.filter(user=user, event=event, status=CONFIRMED).first()
    if not reg:
        raise RegistrationError("ثبت‌نام فعالی برای لغو وجود ندارد.")
    if event.end_at < timezone.now():
        raise RegistrationError("رویداد برگزار شده و لغو ثبت‌نام ممکن نیست.")
    reg.status, reg.cancelled_at = CANCELLED, timezone.now()
    reg.save(update_fields=["status", "cancelled_at"])
    event.sync_status()
    return reg
