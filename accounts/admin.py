from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "get_full_name", "email", "role", "is_active")
    list_filter = ("role", "is_active", "is_staff")
    fieldsets = UserAdmin.fieldsets + (("نقش و تماس", {"fields": ("role", "phone")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("نقش و تماس", {"fields": ("email", "role", "phone")}),)
