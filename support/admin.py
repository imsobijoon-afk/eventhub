from django.contrib import admin

from . import emails
from .models import SupportTicket


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ("ticket_no", "subject", "name", "status", "created_at")
    list_filter = ("status",)
    list_editable = ("status",)
    search_fields = ("ticket_no", "subject", "name", "email")
    readonly_fields = ("ticket_no", "created_at", "user", "name", "email", "subject", "message")
    fields = ("ticket_no", "user", "name", "email", "subject", "message", "status", "reply", "created_at")

    def save_model(self, request, obj, form, change):
        old_reply = SupportTicket.objects.filter(pk=obj.pk).values_list("reply", flat=True).first() if change else ""
        super().save_model(request, obj, form, change)
        if obj.reply and obj.reply != old_reply:  # فقط وقتی پاسخ جدید ثبت می‌شود
            emails.notify_reply(obj)
