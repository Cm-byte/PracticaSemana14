"""Rutas principales de product_service."""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

from api.health import health

urlpatterns = [
    # Página web de la florería (consume /api/products/ con fetch)
    path("", TemplateView.as_view(template_name="api/index.html"), name="inicio"),
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
    path("api-auth/", include("rest_framework.urls")),
    path("health/", health, name="health"),
]