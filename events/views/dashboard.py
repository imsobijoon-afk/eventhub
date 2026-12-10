"""داشبورد آماری برگزارکننده و مدیر."""
from collections import Counter
from datetime import timedelta

from django.db.models import Count, Sum
from django.shortcuts import render
from django.utils import timezone

from accounts.decorators import organizer_required
from accounts.models import User
from registrations.models import Registration

from ..models import Event
from .catalog import annotated_events


def _daily_counts(regs, now, days=14):
    per_day = Counter(timezone.localtime(dt).date() for dt in regs.filter(created_at__gte=now - timedelta(days=days))
                      .values_list("created_at", flat=True))
    today = timezone.localdate()
    daily = [{"day": d, "n": per_day.get(d, 0)} for d in (today - timedelta(days=i) for i in range(days - 1, -1, -1))]
    peak = max([d["n"] for d in daily] + [1])
    for d in daily:
        d["pct"] = round(d["n"] * 100 / peak)
    return daily


@organizer_required
def dashboard(request):
    now, is_admin = timezone.now(), request.user.is_admin_role
    events = Event.objects.all() if is_admin else Event.objects.filter(organizer=request.user)
    regs = Registration.objects.filter(event__in=events, status=Registration.Status.CONFIRMED)
    upcoming = events.filter(end_at__gte=now).exclude(status=Event.Status.CANCELLED)
    upcoming_regs = regs.filter(event__in=upcoming).count()
    capacity = upcoming.aggregate(total=Sum("capacity"))["total"] or 0

    by_category = list(regs.values("event__category__name").annotate(n=Count("id")).order_by("-n"))
    for row in by_category:
        row["name"] = row["event__category__name"] or "بدون دسته"

    mine = annotated_events().filter(pk__in=events.values("pk"))
    ctx = {
        "stats": {
            "events_total": events.count(),
            "events_upcoming": upcoming.count(),
            "events_cancelled": events.filter(status=Event.Status.CANCELLED).count(),
            "regs_total": regs.count(),
            "regs_upcoming": upcoming_regs,
            "checked_in": regs.filter(checked_in_at__isnull=False).count(),
            "fill_rate": round(upcoming_regs * 100 / capacity) if capacity else 0,
        },
        "top_events": mine.order_by("-reg_count", "start_at")[:6],
        "my_events": mine.order_by("-start_at")[:8],
        "by_category": by_category,
        "daily": _daily_counts(regs, now),
        "is_admin": is_admin,
    }
    if is_admin:
        ctx["users_by_role"] = {label: User.objects.filter(role=value).count() for value, label in User.Role.choices}
    return render(request, "events/dashboard.html", ctx)
