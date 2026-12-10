"""ایجاد، ویرایش، حذف و تغییر وضعیت رویداد (برگزارکننده و مدیر)."""
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import organizer_required
from registrations import emails

from ..forms import EventForm
from ..models import Event
from ..permissions import can_manage_event


def _managed_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if not can_manage_event(request.user, event):
        raise PermissionDenied
    return event


@organizer_required
def event_create(request):
    form = EventForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False)
        event.organizer = request.user
        event.save()
        messages.success(request, "رویداد با موفقیت ایجاد شد.")
        return redirect(event)
    return render(request, "events/event_form.html", {"form": form, "title": "رویداد جدید"})


@organizer_required
def event_update(request, pk):
    event = _managed_event(request, pk)
    form = EventForm(request.POST or None, request.FILES or None, instance=event)
    if request.method == "POST" and form.is_valid():
        form.save().sync_status()
        messages.success(request, "تغییرات ذخیره شد.")
        return redirect(event)
    return render(request, "events/event_form.html", {"form": form, "title": "ویرایش رویداد", "event": event})


@organizer_required
def event_delete(request, pk):
    event = _managed_event(request, pk)
    if request.method == "POST":
        event.delete()
        messages.success(request, f"رویداد «{event.title}» حذف شد.")
        return redirect("events:list")
    return render(request, "events/event_confirm_delete.html", {"event": event, "reg_count": event.count_confirmed()})


@organizer_required
@require_POST
def event_set_status(request, pk):
    event, action = _managed_event(request, pk), request.POST.get("action")
    if action == "cancel" and not event.is_cancelled:
        event.status = Event.Status.CANCELLED
        event.save(update_fields=["status", "updated_at"])
        messages.success(request, f"رویداد لغو شد و برای {emails.notify_event_cancelled(event)} نفر ایمیل ارسال شد.")
    elif action == "activate":
        event.status = Event.Status.ACTIVE
        event.save(update_fields=["status", "updated_at"])
        event.sync_status()
        messages.success(request, "رویداد دوباره فعال شد.")
    else:
        messages.error(request, "عملیات نامعتبر است.")
    return redirect(event)
