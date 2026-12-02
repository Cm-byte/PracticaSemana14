"""Endpoint /health/: indica si el servicio y su base de datos están operativos.

- 200 OK                  -> la base de datos responde (el contenedor está sano)
- 503 Service Unavailable -> la base de datos NO responde
Lo usan el HEALTHCHECK del Dockerfile y cualquier balanceador u orquestador.
"""
import logging
import socket
import time

from django.db import connection
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

logger = logging.getLogger("api.health")


@never_cache
@require_GET
def health(request):
    inicio = time.perf_counter()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        db_ok = True
    except Exception as error:  # cualquier fallo de conexión cuenta como "no sano"
        db_ok = False
        logger.error("Health check: la base de datos no responde (%s)", error.__class__.__name__)

    datos = {
        "status": "ok" if db_ok else "error",
        "service": "product_service",
        "database": {
            "engine": connection.vendor,          # postgresql / sqlite
            "status": "up" if db_ok else "down",
        },
        "latency_ms": round((time.perf_counter() - inicio) * 1000, 2),
        "container": socket.gethostname(),        # útil al escalar: muestra qué réplica respondió
        "timestamp": timezone.now().isoformat(),
    }
    return JsonResponse(datos, status=200 if db_ok else 503)