"""نمایش، جستجو و جزئیات رویدادها."""
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from registrations.models import Registration

from ..forms import CommentForm
from ..models import Category, Comment, Event, Like
from ..permissions import can_manage_event


def my_event_ids(user, event_ids=None):
    if not user.is_authenticated or event_ids == []:
        return set()
    registrations = Registration.objects.filter(user=user, status=Registration.Status.CONFIRMED)
    if event_ids is not None:
        registrations = registrations.filter(event_id__in=event_ids)
    return set(registrations.values_list("event_id", flat=True))


def annotated_events():
    return Event.objects.select_related("category", "organizer").annotate(
        reg_count=Count("registrations", filter=Q(registrations__status="confirmed"), distinct=True),
        like_count=Count("likes", distinct=True),
    )


def event_list(request):
    qs, now, get = annotated_events(), timezone.now(), request.GET.get
    q, category, kind, status = get("q", "").strip(), get("category", ""), get("kind", ""), get("status", "")
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(location__icontains=q))
    if category.isdigit():
        qs = qs.filter(category_id=category)
    if kind in Event.Kind.values:
        qs = qs.filter(kind=kind)
    if status in Event.Status.values:
        qs = qs.filter(status=status)
    if get("free") == "1":
        qs = qs.filter(price=0)

    when = get("when") if get("when") in ("past", "all") else "upcoming"
    if when == "past":
        qs = qs.filter(end_at__lt=now).order_by("-start_at")
    elif when == "all":
        qs = qs.order_by("-start_at")
    else:
        qs = qs.filter(end_at__gte=now).order_by("start_at")

    params = request.GET.copy()
    params.pop("page", None)
    page = Paginator(qs, 9).get_page(get("page"))
    ctx = {
        "page": page,
        "categories": Category.objects.all(),
        "kinds": Event.Kind.choices,
        "statuses": Event.Status.choices,
        "filters": {"q": q, "category": category, "kind": kind, "status": status, "when": when, "free": get("free")},
        "querystring": params.urlencode(),
        "my_ids": my_event_ids(request.user, [e.pk for e in page.object_list]),
    }
    return render(request, "events/event_list.html", ctx)


def event_detail(request, pk):
    event = get_object_or_404(annotated_events(), pk=pk)
    user, registration, liked = request.user, None, False
    if user.is_authenticated:
        registration = Registration.objects.filter(user=user, event=event).first()
        liked = Like.objects.filter(user=user, event=event).exists()
    comments = (
        Comment.objects.filter(event=event, parent__isnull=True).select_related("user")
        .prefetch_related(Prefetch("replies", queryset=Comment.objects.select_related("user")))
        .order_by("-created_at")
    )
    ctx = {"event": event, "registration": registration, "liked": liked, "comments": comments,
           "comment_form": CommentForm(), "can_manage": can_manage_event(user, event)}
    return render(request, "events/event_detail.html", ctx)


@login_required
def favorites(request):
    events = annotated_events().filter(likes__user=request.user).order_by("start_at")
    return render(request, "events/favorites.html", {
        "events": events,
        "my_ids": my_event_ids(request.user, events.values("pk")),
    })
