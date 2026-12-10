from django.urls import path

from . import views

app_name = "registrations"

urlpatterns = [
    path("mine/", views.my_registrations, name="mine"),
    path("event/<int:event_id>/register/", views.register, name="register"),
    path("event/<int:event_id>/cancel/", views.cancel, name="cancel"),
    path("event/<int:event_id>/attendees/", views.attendees, name="attendees"),
    path("event/<int:event_id>/attendees.csv", views.attendees_csv, name="attendees_csv"),
    path("event/<int:event_id>/checkin-lookup/", views.checkin_lookup, name="checkin_lookup"),
    path("ticket/<uuid:token>/", views.ticket, name="ticket"),
    path("ticket/<uuid:token>/qr.png", views.qr_png, name="qr"),
    path("checkin/<uuid:token>/", views.checkin, name="checkin"),
]
