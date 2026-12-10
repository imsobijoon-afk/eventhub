from django.urls import path

from . import views

app_name = "events"

urlpatterns = [
    path("", views.event_list, name="list"),
    path("events/new/", views.event_create, name="create"),
    path("events/<int:pk>/", views.event_detail, name="detail"),
    path("events/<int:pk>/edit/", views.event_update, name="update"),
    path("events/<int:pk>/delete/", views.event_delete, name="delete"),
    path("events/<int:pk>/status/", views.event_set_status, name="set_status"),
    path("events/<int:pk>/like/", views.like_toggle, name="like"),
    path("events/<int:pk>/comments/add/", views.comment_add, name="comment_add"),
    path("comments/<int:pk>/delete/", views.comment_delete, name="comment_delete"),
    path("favorites/", views.favorites, name="favorites"),
    path("dashboard/", views.dashboard, name="dashboard"),
]
