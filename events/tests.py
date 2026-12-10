from django.test import TestCase
from django.utils import timezone

from accounts.models import User
from registrations.models import Registration

from .models import Event
from .views.catalog import my_event_ids


class MyEventIdsTests(TestCase):
    def test_event_ids_can_be_limited_to_a_queryset(self):
        user = User.objects.create_user(username="user", email="user@example.com", password="Pass12345!x")
        event = Event.objects.create(
            title="کارگاه", description="", organizer=user, location="شیراز",
            start_at=timezone.now(), end_at=timezone.now(), capacity=1,
        )
        other_event = Event.objects.create(
            title="سمینار", description="", organizer=user, location="تهران",
            start_at=timezone.now(), end_at=timezone.now(), capacity=1,
        )
        Registration.objects.create(user=user, event=event)
        Registration.objects.create(user=user, event=other_event)

        selected_ids = Event.objects.filter(pk=event.pk).values("pk")

        self.assertEqual(my_event_ids(user, selected_ids), {event.pk})
        self.assertEqual(my_event_ids(user), {event.pk, other_event.pk})
