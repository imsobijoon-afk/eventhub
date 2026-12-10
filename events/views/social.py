"""علاقه‌مندی (Like) و نظرات."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from ..forms import CommentForm
from ..models import Comment, Event, Like
from ..permissions import can_manage_event


def _safe_next(request, fallback):
    nxt = request.POST.get("next", "")
    ok = url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure())
    return nxt if nxt and ok else fallback


@login_required
@require_POST
def like_toggle(request, pk):
    event = get_object_or_404(Event, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, event=event)
    if not created:
        like.delete()
    return redirect(_safe_next(request, event.get_absolute_url()))


@login_required
@require_POST
def comment_add(request, pk):
    event = get_object_or_404(Event, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.event, comment.user = event, request.user
        parent_id = request.POST.get("parent", "")
        if parent_id.isdigit():
            comment.parent = Comment.objects.filter(pk=parent_id, event=event, parent__isnull=True).first()
        comment.save()
        messages.success(request, "نظر شما ثبت شد.")
    else:
        messages.error(request, "متن نظر نامعتبر است.")
    return redirect(f"{event.get_absolute_url()}#comments")


@login_required
@require_POST
def comment_delete(request, pk):
    comment = get_object_or_404(Comment.objects.select_related("event"), pk=pk)
    if comment.user_id != request.user.id and not can_manage_event(request.user, comment.event):
        raise PermissionDenied
    comment.delete()
    messages.success(request, "نظر حذف شد.")
    return redirect(f"{comment.event.get_absolute_url()}#comments")
