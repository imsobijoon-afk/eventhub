from django.contrib import admin

from .models import Category, Comment, Event, Like


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "organizer", "start_at", "capacity", "status")
    list_filter = ("status", "kind", "category")
    search_fields = ("title", "location")
    date_hierarchy = "start_at"


admin.site.register(Like)
admin.site.register(Comment)
