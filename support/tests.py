from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User

from . import emails
from .models import SupportTicket


class SupportTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="sara", password="Pass12345!", first_name="سارا",
                                             last_name="محمدی", email="sara@example.com")
        self.other = User.objects.create_user(username="ali", password="Pass12345!", first_name="علی",
                                              last_name="رضایی", email="ali@example.com")

    def make_ticket(self, user, subject="موضوع تست"):
        return SupportTicket.objects.create(user=user, name=user.display_name, email=user.email,
                                            subject=subject, message="متن کامل پیام برای آزمایش")

    def test_guest_is_sent_to_login(self):
        response = self.client.get(reverse("support:contact"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response["Location"])

    def test_logged_in_user_gets_numbered_ticket(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("support:contact"),
                                    {"subject": "مشکل ثبت‌نام", "message": "نمی‌توانم بلیت را ببینم."})
        ticket = SupportTicket.objects.get()
        self.assertTrue(ticket.ticket_no.startswith("TK-"))
        self.assertEqual(ticket.user, self.user)
        self.assertRedirects(response, reverse("support:ticket", args=[ticket.ticket_no]))

    def test_short_message_is_rejected(self):
        self.client.force_login(self.user)
        self.client.post(reverse("support:contact"), {"subject": "سلام", "message": "کوتاه"})
        self.assertEqual(SupportTicket.objects.count(), 0)

    def test_user_sees_only_own_tickets(self):
        mine = self.make_ticket(self.user, "تیکت من")
        self.make_ticket(self.other, "تیکت دیگری")
        self.client.force_login(self.user)
        response = self.client.get(reverse("support:mine"))
        self.assertContains(response, mine.ticket_no)
        self.assertNotContains(response, "تیکت دیگری")

    def test_other_user_cannot_open_ticket(self):
        ticket = self.make_ticket(self.user)
        self.client.force_login(self.other)
        response = self.client.get(reverse("support:ticket", args=[ticket.ticket_no]))
        self.assertEqual(response.status_code, 404)

    def test_reply_marks_ticket_answered(self):
        ticket = self.make_ticket(self.user)
        self.assertEqual(ticket.status, SupportTicket.Status.OPEN)
        ticket.reply = "پاسخ پشتیبانی"
        ticket.save()
        ticket.refresh_from_db()
        self.assertEqual(ticket.status, SupportTicket.Status.ANSWERED)


@override_settings(SUPPORT_EMAIL="support@test.local")
class SupportEmailTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="sara", password="Pass12345!", first_name="سارا",
                                             last_name="محمدی", email="sara@example.com")

    def test_new_ticket_sends_mail_to_support(self):
        self.client.force_login(self.user)
        self.client.post(reverse("support:contact"), {"subject": "سوال", "message": "متن کافی برای آزمایش"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["support@test.local"])

    def test_reply_sends_mail_to_user(self):
        ticket = SupportTicket.objects.create(user=self.user, name="سارا محمدی", email="sara@example.com",
                                              subject="سوال", message="متن کافی برای آزمایش")
        ticket.reply = "پاسخ آزمایشی"
        emails.notify_reply(ticket)
        self.assertEqual(mail.outbox[-1].to, ["sara@example.com"])
        self.assertIn(ticket.ticket_no, mail.outbox[-1].subject)
