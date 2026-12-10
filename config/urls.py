from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve as media_serve
from django.views.generic import TemplateView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("registrations/", include("registrations.urls")),
    path("faq/", TemplateView.as_view(template_name="pages/faq.html"), name="faq"),
    path("support/", include("support.urls")),
    path("", include("events.urls")),
]

urlpatterns += [
    re_path(r"^%s(?P<path>.*)$" % settings.MEDIA_URL.lstrip("/"), media_serve, {"document_root": settings.MEDIA_ROOT}),
]
