from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("apps.users.api.urls")),
    path("api/", include("apps.events.api.urls")),
]
