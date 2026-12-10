import logging

from django.conf import settings
from django.core.mail import EmailMessage

logger = logging.getLogger(__name__)


def _send(to, subject, body):
    if not to:
        return
    try:
        EmailMessage(subject, body, settings.DEFAULT_FROM_EMAIL, [to]).send()
    except Exception:
        # خطای ارسال ایمیل نباید ثبت تیکت را خراب کند؛ فقط در لاگ ثبت می‌شود
        logger.exception("ارسال ایمیل تیکت «%s» ناموفق بود", subject)


def notify_new_ticket(ticket):
    body = (
        f"تیکت جدید ثبت شد.\n\n"
        f"شماره‌ی تیکت: {ticket.ticket_no}\n"
        f"نام کاربر: {ticket.name}\n"
        f"ایمیل کاربر: {ticket.email}\n"
        f"موضوع: {ticket.subject}\n\n"
        f"متن پیام:\n{ticket.message}\n\n"
        f"پاسخ را از پنل ادمین سایت ثبت کنید."
    )
    _send(settings.SUPPORT_EMAIL, f"[{ticket.ticket_no}] {ticket.subject}", body)


def notify_reply(ticket):
    body = (
        f"سلام {ticket.name}،\n\n"
        f"پاسخ پشتیبانی به تیکت {ticket.ticket_no} ثبت شد:\n\n"
        f"{ticket.reply}\n\n"
        f"وضعیت تیکت را در بخش «تیکت‌های من» سایت ببینید.\n\n"
        f"ایونت‌هاب"
    )
    _send(ticket.email, f"پاسخ به تیکت {ticket.ticket_no}", body)
