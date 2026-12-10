from django.urls import path

from . import views

app_name = "support"

urlpatterns = [
    path("", views.contact, name="contact"),
    path("mine/", views.my_tickets, name="mine"),
    path("ticket/<str:ticket_no>/", views.ticket_detail, name="ticket"),
]
