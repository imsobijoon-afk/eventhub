from django.contrib import admin

from .models import Registration


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("user", "event", "status", "created_at", "checked_in_at")
    list_filter = ("status", "event")
    search_fields = ("user__username", "user__email", "event__title")
    readonly_fields = ("token",)
