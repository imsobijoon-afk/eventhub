import csv
import io
import re

import qrcode
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import organizer_required
from events.models import Event
from events.permissions import can_manage_event

from . import emails, services
from .models import Registration

UUID_RE = re.compile(r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")


def _run(request, action, event_id):
    try:
        return action(request.user, event_id)
    except Event.DoesNotExist:
        raise Http404
    except services.RegistrationError as exc:
        messages.error(request, str(exc))


@login_required
@require_POST
def register(request, event_id):
    reg = _run(request, services.register_user, event_id)
    if not reg:
        return redirect("events:detail", pk=event_id)
    emails.send_registration_confirmation(reg, request)
    messages.success(request, "ثبت‌نام شما انجام شد. بلیت و QR Code ورود در همین صفحه است.")
    return redirect(reg.get_ticket_url())


@login_required
@require_POST
def cancel(request, event_id):
    reg = _run(request, services.cancel_registration, event_id)
    if reg:
        emails.send_cancellation_notice(reg)
        messages.success(request, "ثبت‌نام شما لغو شد.")
    return redirect("events:detail", pk=event_id)


@login_required
def my_registrations(request):
    regs = Registration.objects.filter(user=request.user).select_related("event").order_by("-event__start_at")
    return render(request, "registrations/my_registrations.html", {"registrations": regs})


def _ticket(request, token):
    reg = get_object_or_404(Registration.objects.select_related("user", "event"), token=token)
    if reg.user_id != request.user.id and not can_manage_event(request.user, reg.event):
        raise PermissionDenied
    return reg


@login_required
def ticket(request, token):
    reg = _ticket(request, token)
    return render(request, "registrations/ticket.html", {"reg": reg, "event": reg.event})


@login_required
def qr_png(request, token):
    reg = _ticket(request, token)
    buf = io.BytesIO()
    qrcode.make(request.build_absolute_uri(reverse("registrations:checkin", args=[reg.token])), box_size=8, border=2).save(buf, format="PNG")
    response = HttpResponse(buf.getvalue(), content_type="image/png")
    response["Cache-Control"] = "private, max-age=3600"
    return response


@login_required
def checkin(request, token):
    reg = get_object_or_404(Registration.objects.select_related("user", "event"), token=token)
    if not can_manage_event(request.user, reg.event):
        raise PermissionDenied
    if request.method == "POST":
        if not reg.is_confirmed:
            messages.error(request, "این ثبت‌نام لغو شده و ورود مجاز نیست.")
        elif reg.checked_in_at:
            messages.warning(request, "حضور این فرد قبلاً ثبت شده است.")
        else:
            reg.checked_in_at = timezone.now()
            reg.save(update_fields=["checked_in_at"])
            messages.success(request, f"حضور «{reg.user.display_name}» ثبت شد.")
        return redirect("registrations:checkin", token=reg.token)
    return render(request, "registrations/checkin.html", {"reg": reg, "event": reg.event})


def _managed_event(request, event_id):
    event = get_object_or_404(Event, pk=event_id)
    if not can_manage_event(request.user, event):
        raise PermissionDenied
    return event


@organizer_required
@require_POST
def checkin_lookup(request, event_id):
    event = _managed_event(request, event_id)
    match = UUID_RE.search(request.POST.get("code", ""))
    reg = Registration.objects.filter(token=match.group(0), event=event).first() if match else None
    if reg:
        return redirect("registrations:checkin", token=reg.token)
    messages.error(request, "کد بلیت معتبر نیست یا متعلق به این رویداد نیست.")
    return redirect("registrations:attendees", event_id=event.pk)


@organizer_required
def attendees(request, event_id):
    event = _managed_event(request, event_id)
    regs = event.registrations.select_related("user").order_by("created_at")
    confirmed = [r for r in regs if r.is_confirmed]
    ctx = {"event": event, "registrations": regs, "confirmed_count": len(confirmed),
           "checked_in_count": sum(1 for r in confirmed if r.checked_in_at)}
    return render(request, "registrations/attendees.html", ctx)


def _csv_safe(value):
    text = str(value or "")
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@organizer_required
def attendees_csv(request, event_id):
    event = _managed_event(request, event_id)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="attendees-event-{event.pk}.csv"'
    response.write("﻿")
    writer = csv.writer(response)
    writer.writerow(["ردیف", "نام کاربری", "نام و نام خانوادگی", "ایمیل", "موبایل", "وضعیت", "زمان ثبت‌نام", "حضور"])
    for i, r in enumerate(event.registrations.select_related("user").order_by("created_at"), 1):
        u = r.user
        writer.writerow([
            i, *map(_csv_safe, (u.username, u.get_full_name(), u.email, u.phone)), r.get_status_display(),
            timezone.localtime(r.created_at).strftime("%Y-%m-%d %H:%M"), "بله" if r.checked_in_at else "خیر",
        ])
    return response

