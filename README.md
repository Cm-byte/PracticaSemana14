# Florería - product_service (Django + DRF en Docker)

Microservicio de productos de una florería: API REST con Django REST Framework, contenedorizada con Docker (multi-stage, usuario no-root) y orquestada con Docker Compose junto a PostgreSQL 15.

**Curso:** Desarrollo de Aplicaciones Web (IS093A), UNCP. Semana 14.
**Autora:** Ramos Tacza Camilda

## Requisitos

- Docker Desktop con Docker Compose v2
- Git

## Instalación y despliegue

```bash
git clone https://github.com/Cm-byte/PracticaSemana14.git
cd product_service
cp .env.example .env          # en Windows: copy .env.example .env  (y completar los valores)
docker compose up --build -d
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

| Acción | Comando |
|---|---|
| Ver servicios | `docker compose ps` |
| Ver logs | `docker compose logs web` |
| Escalar a 2 réplicas | `docker compose up -d --scale web=2` |
| Ver recursos | `docker stats --no-stream` |
| Detener | `docker compose down` |
| Detener y borrar datos | `docker compose down -v` |

## Arquitectura

```mermaid
flowchart LR
    U[Navegador / Postman] -->|HTTP :8000-8001| W1
    U -->|HTTP| W2
    subgraph frontend [Red frontend]
        W1[web-1<br/>Django + gunicorn]
        W2[web-2<br/>Django + gunicorn]
    end
    subgraph backend [Red backend - internal]
        DB[(db<br/>PostgreSQL 15)]
    end
    W1 -->|5432| DB
    W2 -->|5432| DB
    DB --- V[(Volumen<br/>postgres_data)]
```

```
Host (Windows)
 │  :8000 / :8001
 ▼
┌──────────── red frontend ────────────┐
│  web-1 (gunicorn)   web-2 (gunicorn) │
└──────────────┬───────────────────────┘
┌──────────────┴── red backend (internal) ──┐
│          db (PostgreSQL 15)               │
│          volumen: postgres_data           │
└───────────────────────────────────────────┘
```

## Endpoints

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/` | Página web de la florería (consume la API con fetch) |
| GET | `/api/products/` | Listar productos (paginado, 10 por página) |
| POST | `/api/products/` | Crear producto (autenticado) |
| GET | `/api/products/{id}/` | Detalle |
| PUT / PATCH | `/api/products/{id}/` | Actualizar (autenticado) |
| DELETE | `/api/products/{id}/` | Eliminar (autenticado) |
| GET | `/health/` | Estado del servicio y de la BD (200 / 503) |
| GET | `/admin/` | Panel de administración |

Ejemplo de `/health/`:

```json
{"status": "ok", "service": "product_service", "database": {"engine": "postgresql", "status": "up"},
 "latency_ms": 2.5, "container": "a1b2c3d4e5f6", "timestamp": "2026-12-02T19:10:00+00:00"}
```

## Decisiones técnicas

1. **Multi-stage build:** la etapa *builder* genera wheels y la etapa *runtime* solo los instala; la imagen final no lleva herramientas de compilación.
2. **Caché de capas:** `requirements.txt` se copia antes que el código; si solo cambia el código, las dependencias no se reinstalan.
3. **Usuario no-root (`app`):** si alguien vulnera la aplicación, no obtiene privilegios de root en el contenedor.
4. **gunicorn en vez de runserver**, con `graceful-timeout` para terminar las peticiones en curso al apagarse.
5. **WhiteNoise** sirve los archivos estáticos sin necesitar Nginx.
6. **Variables de entorno:** credenciales en `.env` (no se sube); `.env.example` documenta las variables. `db` solo recibe sus 3 variables.
7. **Red `backend` interna:** PostgreSQL no publica puertos al host; solo `web` lo alcanza.
8. **Volumen `postgres_data`:** los datos persisten aunque se borre el contenedor.
9. **Health check real:** `/health/` ejecuta `SELECT 1`; el `HEALTHCHECK` del Dockerfile y el `depends_on: service_healthy` lo usan.
10. **Rango de puertos `8000-8001`:** permite `--scale web=2` sin conflicto de puertos.
11. **Logs estructurados (JSON)** hacia stdout, consultables con `docker compose logs`.

## Problemas encontrados y soluciones

| Problema | Solución |
|---|---|
| `docker` no se reconocía en la terminal de VS Code | VS Code se abrió antes de instalar Docker Desktop; se cerró y se volvió a abrir |
| `failed to read dockerfile: no such file` | El comando se ejecutó fuera de la carpeta del proyecto; se usó `cd product_service` |
| Contenido YAML pegado en la terminal | El `docker-compose.yml` se crea como archivo, no se ejecuta |
| `web` quedó en el puerto 8001 | El 8000 estaba ocupado por el `runserver` local; se detuvo |
| Disco C sin espacio | Docker Desktop se instaló con los datos en otro disco (`--wsl-default-data-root`) |