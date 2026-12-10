import logging

from django.conf import settings
from django.core.mail import EmailMessage

from .models import Registration

logger = logging.getLogger(__name__)
SIGN = "\n\nایونت‌هاب"


def _send(user, subject, text):
    if not user.email:
        return
    body = f"سلام {user.display_name}،\n\n{text}{SIGN}"
    try:
        EmailMessage(subject, body, settings.DEFAULT_FROM_EMAIL, [user.email]).send()
    except Exception:
        logger.exception("ارسال ایمیل «%s» به %s ناموفق بود", subject, user.email)


def _ticket(reg, request):
    url = reg.get_ticket_url()
    return request.build_absolute_uri(url) if request else url


def send_registration_confirmation(reg, request=None):
    e = reg.event
    _send(reg.user, f"تأیید ثبت‌نام: {e.title}",
          f"ثبت‌نام شما در «{e.title}» تأیید شد.\nمکان: {e.location}\nبلیت و QR Code ورود: {_ticket(reg, request)}")


def send_cancellation_notice(reg):
    _send(reg.user, f"لغو ثبت‌نام: {reg.event.title}", f"ثبت‌نام شما در «{reg.event.title}» لغو شد.")


def send_reminder(reg, request=None):
    e = reg.event
    _send(reg.user, f"یادآوری: {e.title}",
          f"یادآوری: «{e.title}» فردا برگزار می‌شود.\nمکان: {e.location}\nبلیت: {_ticket(reg, request)}")


def notify_event_cancelled(event):
    regs = Registration.objects.filter(event=event, status=Registration.Status.CONFIRMED).select_related("user")
    sent = 0
    for r in regs:
        if r.user.email:
            _send(r.user, f"لغو رویداد: {event.title}", f"متأسفانه رویداد «{event.title}» لغو شد.")
            sent += 1
    return sent
