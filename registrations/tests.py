from datetime import timedelta

from django.core import mail
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from events.models import Event
from events.templatetags.jalali import gregorian_to_jalali, jdate, toman
from registrations import emails, services
from registrations.models import Registration


def make_user(username, role=User.Role.ATTENDEE, **kw):
    return User.objects.create_user(username=username, email=f"{username}@example.com", password="Pass12345!x", role=role, **kw)


def make_event(organizer, capacity=2, **kw):
    now = timezone.now()
    defaults = dict(
        title="کارگاه تست", description="توضیحات", kind="workshop", location="شیراز",
        start_at=now + timedelta(days=3), end_at=now + timedelta(days=3, hours=2), capacity=capacity, price=0, organizer=organizer,
    )
    defaults.update(kw)
    return Event.objects.create(**defaults)


class RegistrationLogicTests(TestCase):
    def setUp(self):
        self.org = make_user("org", User.Role.ORGANIZER)
        self.event = make_event(self.org, capacity=2)
        self.u1, self.u2, self.u3 = make_user("u1"), make_user("u2"), make_user("u3")

    def test_capacity_enforced_and_status_full(self):
        services.register_user(self.u1, self.event.pk)
        services.register_user(self.u2, self.event.pk)
        self.event.refresh_from_db()
        self.assertEqual(self.event.status, Event.Status.FULL)
        with self.assertRaises(services.RegistrationError):
            services.register_user(self.u3, self.event.pk)
        self.assertEqual(self.event.count_confirmed(), 2)

    def test_duplicate_registration_blocked(self):
        services.register_user(self.u1, self.event.pk)
        with self.assertRaises(services.RegistrationError):
            services.register_user(self.u1, self.event.pk)
        self.assertEqual(Registration.objects.filter(user=self.u1, event=self.event).count(), 1)

    def test_cancel_frees_seat_and_reregister(self):
        services.register_user(self.u1, self.event.pk)
        services.register_user(self.u2, self.event.pk)
        services.cancel_registration(self.u1, self.event.pk)
        self.event.refresh_from_db()
        self.assertEqual(self.event.status, Event.Status.ACTIVE)
        services.register_user(self.u3, self.event.pk)
        services.register_user
        with self.assertRaises(services.RegistrationError):
            services.register_user(self.u1, self.event.pk)

    def test_cancelled_and_past_events_rejected(self):
        self.event.status = Event.Status.CANCELLED
        self.event.save()
        with self.assertRaises(services.RegistrationError):
            services.register_user(self.u1, self.event.pk)
        past = make_event(self.org, title="گذشته", start_at=timezone.now() - timedelta(days=2), end_at=timezone.now() - timedelta(days=1))
        with self.assertRaises(services.RegistrationError):
            services.register_user(self.u1, past.pk)


class PermissionTests(TestCase):
    def setUp(self):
        self.org = make_user("org", User.Role.ORGANIZER)
        self.other_org = make_user("org2", User.Role.ORGANIZER)
        self.admin = make_user("boss", User.Role.ADMIN)
        self.user = make_user("user")
        self.event = make_event(self.org)

    def login(self, user):
        c = Client()
        c.force_login(user)
        return c

    def test_anonymous_redirected_to_login(self):
        r = Client().get(reverse("events:create"))
        self.assertEqual(r.status_code, 302)
        self.assertIn("/accounts/login/", r["Location"])

    def test_attendee_cannot_create_or_see_dashboard(self):
        c = self.login(self.user)
        self.assertEqual(c.get(reverse("events:create")).status_code, 403)
        self.assertEqual(c.get(reverse("events:dashboard")).status_code, 403)

    def test_organizer_only_manages_own_events(self):
        self.assertEqual(self.login(self.org).get(reverse("events:update", args=[self.event.pk])).status_code, 200)
        self.assertEqual(self.login(self.other_org).get(reverse("events:update", args=[self.event.pk])).status_code, 403)
        self.assertEqual(self.login(self.other_org).post(reverse("events:delete", args=[self.event.pk])).status_code, 403)
        self.assertEqual(self.login(self.admin).get(reverse("events:update", args=[self.event.pk])).status_code, 200)

    def test_dashboard_for_organizer_and_admin(self):
        self.assertEqual(self.login(self.org).get(reverse("events:dashboard")).status_code, 200)
        self.assertEqual(self.login(self.admin).get(reverse("events:dashboard")).status_code, 200)

    def test_user_management_admin_only(self):
        self.assertEqual(self.login(self.org).get(reverse("accounts:user_list")).status_code, 403)
        c = self.login(self.admin)
        self.assertEqual(c.get(reverse("accounts:user_list")).status_code, 200)
        c.post(reverse("accounts:user_set_role", args=[self.user.pk]), {"role": "organizer"})
        self.user.refresh_from_db()
        self.assertEqual(self.user.role, "organizer")

    def test_signup_always_creates_attendee(self):
        r = Client().post(
            reverse("accounts:signup"),
            {"username": "newbie", "first_name": "نو", "last_name": "کاربر", "email": "n@example.com", "phone": "",
             "password1": "Str0ng-Pass-99", "password2": "Str0ng-Pass-99", "role": "admin", "is_superuser": "on"},
        )
        self.assertEqual(r.status_code, 302)
        u = User.objects.get(username="newbie")
        self.assertEqual(u.role, User.Role.ATTENDEE)
        self.assertFalse(u.is_superuser)

    def test_csrf_enforced(self):
        c = Client(enforce_csrf_checks=True)
        c.force_login(self.user)
        r = c.post(reverse("registrations:register", args=[self.event.pk]))
        self.assertEqual(r.status_code, 403)
        self.assertFalse(Registration.objects.exists())

    def test_register_via_view_and_duplicate_message(self):
        c = self.login(self.user)
        r = c.post(reverse("registrations:register", args=[self.event.pk]))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Registration.objects.count(), 1)
        c.post(reverse("registrations:register", args=[self.event.pk]))
        self.assertEqual(Registration.objects.count(), 1)

    def test_comment_and_like(self):
        c = self.login(self.user)
        c.post(reverse("events:like", args=[self.event.pk]))
        self.assertEqual(self.event.likes.count(), 1)
        c.post(reverse("events:like", args=[self.event.pk]))
        self.assertEqual(self.event.likes.count(), 0)
        c.post(reverse("events:comment_add", args=[self.event.pk]), {"body": "سلام"})
        self.assertEqual(self.event.comments.count(), 1)
        r = c.post(reverse("events:like", args=[self.event.pk]), {"next": "https://evil.example/"})
        self.assertEqual(r["Location"], self.event.get_absolute_url())


class TicketCsvCheckinTests(TestCase):
    def setUp(self):
        self.org = make_user("org", User.Role.ORGANIZER)
        self.user = make_user("=cmd", first_name="=SUM(A1)", last_name="x")
        self.other = make_user("other")
        self.event = make_event(self.org, capacity=5)
        self.reg = services.register_user(self.user, self.event.pk)

    def client_for(self, user):
        c = Client()
        c.force_login(user)
        return c

    def test_qr_only_for_owner_or_manager(self):
        url = reverse("registrations:qr", args=[self.reg.token])
        r = self.client_for(self.user).get(url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Type"], "image/png")
        self.assertTrue(r.content.startswith(b"\x89PNG"))
        self.assertEqual(self.client_for(self.other).get(url).status_code, 403)
        self.assertEqual(self.client_for(self.org).get(url).status_code, 200)

    def test_checkin_by_organizer_only(self):
        url = reverse("registrations:checkin", args=[self.reg.token])
        self.assertEqual(self.client_for(self.user).post(url).status_code, 403)
        self.client_for(self.org).post(url)
        self.reg.refresh_from_db()
        self.assertIsNotNone(self.reg.checked_in_at)

    def test_checkin_lookup_by_code(self):
        url = reverse("registrations:checkin_lookup", args=[self.event.pk])
        r = self.client_for(self.org).post(url, {"code": f"http://x/registrations/checkin/{self.reg.token}/"})
        self.assertEqual(r["Location"], reverse("registrations:checkin", args=[self.reg.token]))

    def test_csv_export_permissions_and_safety(self):
        url = reverse("registrations:attendees_csv", args=[self.event.pk])
        self.assertEqual(self.client_for(self.user).get(url).status_code, 403)
        r = self.client_for(self.org).get(url)
        self.assertEqual(r.status_code, 200)
        text = r.content.decode("utf-8")
        self.assertTrue(text.startswith("﻿"))
        self.assertIn("'=cmd", text)
        self.assertIn("'=SUM(A1) x", text)


class EmailTests(TestCase):
    def test_confirmation_email_is_sent(self):
        org, user = make_user("org", User.Role.ORGANIZER), make_user("u")
        event = make_event(org)
        self.client.force_login(user)
        self.client.post(reverse("registrations:register", args=[event.pk]))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [user.email])
        self.assertIn("تأیید ثبت‌نام", mail.outbox[0].subject)

    def test_cancelled_event_notifies_confirmed_attendees(self):
        org, user = make_user("org", User.Role.ORGANIZER), make_user("u")
        event = make_event(org)
        services.register_user(user, event.pk)
        mail.outbox.clear()
        self.assertEqual(emails.notify_event_cancelled(event), 1)
        self.assertEqual(mail.outbox[0].to, [user.email])


class JalaliTests(TestCase):
    def test_conversion(self):
        self.assertEqual(gregorian_to_jalali(2026, 11, 28), (1405, 9, 7))
        self.assertEqual(gregorian_to_jalali(2026, 3, 21), (1405, 1, 1))
        self.assertEqual(jdate(timezone.datetime(2026, 11, 28).date()), "۷ آذر ۱۴۰۵")

    def test_toman(self):
        self.assertEqual(toman(0), "رایگان")
        self.assertEqual(toman(1200000), "۱٬۲۰۰٬۰۰۰ تومان")
