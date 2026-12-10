from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .decorators import admin_required
from .forms import ProfileForm, SignUpForm
from .models import User


def signup(request):
    if request.user.is_authenticated:
        return redirect("events:list")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "حساب شما ساخته شد. خوش آمدید!")
        return redirect("events:list")
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "پروفایل به‌روزرسانی شد.")
        return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {"form": form})


@admin_required
def user_list(request):
    q = request.GET.get("q", "").strip()
    users = User.objects.order_by("-date_joined")
    if q:
        users = users.filter(
            Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(email__icontains=q)
        )
    page = Paginator(users, 20).get_page(request.GET.get("page"))
    return render(request, "accounts/user_list.html", {"page": page, "q": q, "roles": User.Role.choices})


@admin_required
@require_POST
def user_set_role(request, pk):
    target = get_object_or_404(User, pk=pk)
    role = request.POST.get("role")
    if role not in User.Role.values:
        messages.error(request, "نقش نامعتبر است.")
    elif target.pk == request.user.pk:
        messages.error(request, "نمی‌توانید نقش خودتان را تغییر دهید.")
    elif target.is_superuser:
        messages.error(request, "نقش سوپر‌یوزر قابل تغییر نیست.")
    else:
        target.role = role
        target.save(update_fields=["role"])
        messages.success(request, f"نقش «{target.display_name}» به «{target.get_role_display()}» تغییر کرد.")
    return redirect("accounts:user_list")
