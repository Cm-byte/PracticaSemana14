# =============================================================================
# Etapa 1: builder -> compila las dependencias como wheels
# =============================================================================
FROM python:3.11-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

# Primero SOLO requirements.txt: si el código cambia pero las dependencias no,
# Docker reutiliza esta capa (cache) y no vuelve a descargar nada
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

# =============================================================================
# Etapa 2: runtime -> imagen final, liviana y sin herramientas de compilación
# =============================================================================
FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Usuario sin privilegios (el contenedor NO corre como root)
RUN groupadd --system app && \
    useradd --system --gid app --home-dir /app --shell /usr/sbin/nologin app

# Instala las dependencias desde los wheels de la etapa builder (sin internet)
COPY --from=builder /wheels /wheels
COPY requirements.txt .
RUN pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt && \
    rm -rf /wheels

# Copia el código (lo excluido en .dockerignore no entra) con dueño "app"
COPY --chown=app:app . .

# Archivos estáticos (admin, DRF) servidos por WhiteNoise
RUN python manage.py collectstatic --noinput && \
    chown -R app:app /app

# A partir de aquí todo se ejecuta como "app"
USER app

EXPOSE 8000

# Health check: el contenedor solo está "healthy" si /health/ responde 200 (BD activa).
# Se usa Python porque la imagen slim no trae curl.
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health/', timeout=4).status == 200 else 1)"

# Servidor de producción (nunca runserver dentro del contenedor).
# --graceful-timeout: al detener, termina las peticiones en curso antes de cerrar
CMD ["gunicorn", "product_service.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--timeout", "30", \
     "--graceful-timeout", "20", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]