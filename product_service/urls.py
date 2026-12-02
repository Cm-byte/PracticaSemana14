"""Rutas principales de product_service."""
from django.contrib import admin
from django.urls import include, path

from api.health import health

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
    path("api-auth/", include("rest_framework.urls")),
    path("health/", health, name="health"),
]