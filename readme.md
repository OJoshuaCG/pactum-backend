# Dynamic Contracts — SaaS Backend

> **Plataforma SaaS multitenant para creación, distribución y firma de contratos dinámicos.**
> Backend construido con FastAPI, arquitectura MVC, API versionada y MariaDB.

---

## ¿Qué es Dynamic Contracts?

Sistema que permite a empresas (tenants) crear formularios wizard a partir de contratos reales.
El cliente final recibe un enlace, completa el wizard paso a paso (con archivos, firmas digitales y campos dinámicos), y el sistema genera el documento final (PDF/DOCX) con sus datos.

**Flujo principal:**
```
Tenant crea contrato (steps + fields + template)
  → Genera submission (access_token)
  → Comparte link al cliente
  → Cliente llena wizard (/public/submissions/{token})
  → Sistema genera documento final
```

---

## Características Técnicas

| Categoría | Funcionalidad |
|---|---|
| **Arquitectura** | MVC (Routes → Controllers → Models), API versionada por sub-apps |
| **Multitenancy** | Aislamiento completo por tenant_id en todas las tablas |
| **Respuestas** | Envelope estándar `ApiResponse[T]` con `success()`, `paginated()`, `empty()` |
| **Middlewares** | Context, Logger, CORS, Rate Limiting, Request Size |
| **Base de Datos** | MariaDB 10.6+ / MySQL 8.0+, SQL directo, pool de conexiones SQLAlchemy |
| **Migraciones** | Alembic configurado |
| **Errores** | Handlers globales: `AppHttpException`, `RequestValidationError`, `RateLimitExceeded` |
| **Paginación** | `PaginationDep` inyectable, respuesta estandarizada |
| **File Upload** | `save_upload()` con validación de tipo y tamaño |
| **Logging** | Logger centralizado con trazabilidad por Request ID |
| **Seguridad** | JWT (`JWTService`), cifrado Fernet, gestión de secretos |

---

## Documentación

| Documento | Descripción |
|---|---|
| [Guía de Inicio](docs/getting-started.md) | Setup local, primer admin, **flujo completo de la API** |
| [Despliegue con Docker](docs/docker-deployment.md) | Docker + Nginx + SSL, checklist de producción |
| [Estructura del Proyecto](docs/project-structure.md) | Organización de carpetas y convenciones |

---

## Inicio Rápido

### 1. Clonar e instalar

```bash
git clone <repositorio>
cd dinamic-contract

# Instalar uv (gestor de paquetes)
# Linux/macOS:
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell):
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

uv sync
```

### 2. Configurar entorno

```bash
cp .env.example .env
# Editar .env con tus credenciales de MariaDB
```

### 3. Crear base de datos

```sql
-- Ejecutar en MariaDB / MySQL
SOURCE docs/database/schema.sql;
```

### 4. Ejecutar

```bash
uv run uvicorn main:app --reload
# Con puerto específico:
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8080
```

### 5. Verificar

| URL | Descripción |
|---|---|
| `http://localhost:8000/health` | Health check |
| `http://localhost:8000/api/v1/docs` | Swagger UI (todos los endpoints) |
| `http://localhost:8000/api/v1/redoc` | ReDoc |

---

## Endpoints de la API v1

Documentación interactiva completa en `/api/v1/docs`.

### Plans — `/api/v1/plans`

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/plans/` | Lista planes activos |
| GET | `/plans/all` | Lista todos los planes (admin) |
| GET | `/plans/{id}` | Detalle de un plan |
| POST | `/plans/` | Crea plan |
| PUT | `/plans/{id}` | Actualiza plan |

### Tenants — `/api/v1/tenants`

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/tenants/` | Lista tenants (filtro por status) |
| POST | `/tenants/` | Crea tenant |
| GET | `/tenants/{id}` | Detalle del tenant |
| PUT | `/tenants/{id}` | Actualiza tenant |
| DELETE | `/tenants/{id}` | Elimina tenant |
| GET | `/tenants/{id}/subscription` | Suscripción activa |
| POST | `/tenants/{id}/subscribe` | Suscribir a un plan |
| GET | `/tenants/{id}/usage` | Estadísticas de uso |

### Clients — `/api/v1/clients`

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/clients/?tenant_id=X` | Lista clientes (paginado) |
| POST | `/clients/` | Registra cliente |
| GET | `/clients/{id}` | Detalle del cliente |
| PUT | `/clients/{id}` | Actualiza cliente |
| DELETE | `/clients/{id}` | Elimina cliente |

### Contracts — `/api/v1/contracts`

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/contracts/?tenant_id=X` | Lista contratos (paginado, filtro por status) |
| POST | `/contracts/` | Crea contrato (status: draft) |
| GET | `/contracts/{id}` | Detalle del contrato |
| PUT | `/contracts/{id}` | Actualiza nombre/descripción |
| PATCH | `/contracts/{id}/status` | Cambia estado: draft→active→archived |
| DELETE | `/contracts/{id}` | Elimina contrato (solo draft/archived) |

**Steps (pasos del wizard):**

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/contracts/{id}/steps` | Lista pasos ordenados |
| POST | `/contracts/{id}/steps` | Agrega paso |
| PUT | `/contracts/{id}/steps/reorder` | Reordena pasos |
| PUT | `/contracts/{id}/steps/{step_id}` | Actualiza paso |
| DELETE | `/contracts/{id}/steps/{step_id}` | Elimina paso |

**Fields (campos del formulario):**

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/contracts/{id}/steps/{sid}/fields` | Lista campos con opciones |
| POST | `/contracts/{id}/steps/{sid}/fields` | Agrega campo |
| PUT | `/contracts/{id}/steps/{sid}/fields/{fid}` | Actualiza campo |
| DELETE | `/contracts/{id}/steps/{sid}/fields/{fid}` | Elimina campo |

**Field Options (select/radio/checkbox):**

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/contracts/{id}/steps/{sid}/fields/{fid}/options` | Lista opciones |
| POST | `.../options` | Agrega opción |
| PUT | `.../options/{oid}` | Actualiza opción |
| DELETE | `.../options/{oid}` | Elimina opción |

**Templates (documento del contrato):**

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/contracts/{id}/templates` | Historial de versiones |
| GET | `/contracts/{id}/templates/current` | Template activo |
| POST | `/contracts/{id}/templates` | Crea nueva versión |

### Submissions — `/api/v1/submissions`

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/submissions/?tenant_id=X` | Lista submissions (paginado, filtros) |
| POST | `/submissions/` | Crea submission (genera access_token) |
| GET | `/submissions/{id}` | Resumen completo |
| PATCH | `/submissions/{id}/status` | Cancela o marca expirada |
| GET | `/submissions/{id}/files` | Lista archivos subidos |
| POST | `/submissions/{id}/files/{field_id}` | Sube archivo |
| GET | `/submissions/{id}/documents` | Lista documentos generados |
| POST | `/submissions/{id}/documents/generate` | Registra documento generado |

### Public Submissions — `/api/v1/public/submissions` *(sin auth)*

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/public/submissions/{token}` | Datos del formulario por token |
| POST | `/public/submissions/{token}/steps/{n}` | Guarda valores del paso N |
| POST | `/public/submissions/{token}/complete` | Completa el formulario |
| POST | `/public/submissions/{token}/files/{field_id}` | Sube archivo (wizard) |
| POST | `/public/submissions/{token}/signatures/{field_id}` | Guarda firma digital |

### AI Import — `/api/v1/ai/import`

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/ai/import/?tenant_id=X` | Lista jobs (paginado) |
| GET | `/ai/import/{id}` | Estado del job |
| POST | `/ai/import/` | Sube documento para análisis con IA |

---

## Variables de Entorno

```env
# ======= Application =======
APP_ENV=development          # development | production
APP_NAME="Dynamic Contracts"
SECRET_KEY=tu_clave_secreta  # python -c "import secrets; print(secrets.token_hex(32))"

# ======= Database (MariaDB / MySQL) =======
DB_HOST=localhost
DB_USER=username
DB_PASS=password
DB_NAME=dinamic_contract
DB_PORT=3306
DB_ENGINE=mysql+pymysql      # sqlite | mysql+pymysql | postgresql+psycopg2

# ======= Logger =======
LOGGER_LEVEL=INFO
LOGGER_MIDDLEWARE_ENABLED=True
LOGGER_MIDDLEWARE_SHOW_HEADERS=False
LOGGER_MIDDLEWARE_SHOW_QUERY_PARAMS=True
LOGGER_MIDDLEWARE_SHOW_BODY=True
LOGGER_MIDDLEWARE_SHOW_PATH_PARAMS=True
LOGGER_EXCEPTIONS_ENABLED=False

# ======= Docs =======
DOCS_ENABLED=True            # False = desactiva /docs, /redoc, /openapi.json

# ======= Rate Limiting =======
RATE_LIMIT_DEFAULT=100/minute

# ======= Pagination =======
PAGINATION_MAX_SIZE=50

# ======= Request Size =======
REQUEST_MAX_SIZE_MB=25       # Subida de archivos hasta 20 MB + overhead

# ======= CORS =======
CORS_ORIGINS=*               # En producción: https://app.tudominio.com
```

---

## Estructura del Proyecto

```
dinamic-contract/
├── app/
│   ├── core/
│   │   ├── context.py          # ContextVars (Request ID, IP, método, ruta)
│   │   ├── database.py         # Clase Database — SQL directo + pool SQLAlchemy
│   │   ├── environments.py     # Variables de entorno centralizadas
│   │   ├── limiter.py          # Singleton Limiter de slowapi
│   │   ├── logger.py           # get_logger() centralizado
│   │   └── versioned_app.py    # Factory create_versioned_app()
│   ├── controllers/
│   │   ├── plan_controller.py
│   │   ├── tenant_controller.py
│   │   ├── client_controller.py
│   │   ├── contract_controller.py  # Steps, Fields, Options, Templates
│   │   ├── submission_controller.py  # Submissions, Files, Signatures, Docs
│   │   ├── ai_import_controller.py
│   │   └── user_controller.py
│   ├── exceptions/
│   │   ├── AppHttpException.py
│   │   ├── HandlerExceptions.py
│   │   └── __init__.py
│   ├── middleware/
│   │   ├── ContextMiddleware.py
│   │   ├── LoggerMiddleware.py
│   │   └── RequestSizeMiddleware.py
│   ├── models/
│   │   ├── base.py                 # DeclarativeBase + TimestampMixin (Alembic)
│   │   ├── plan_model.py
│   │   ├── tenant_model.py         # Tenants + Subscriptions + Usage
│   │   ├── client_model.py
│   │   ├── contract_model.py       # Contracts, Steps, Fields, Options, Templates
│   │   ├── submission_model.py     # Submissions, FieldValues, Files, Signatures, Docs
│   │   ├── ai_import_model.py
│   │   └── user_model.py
│   ├── routes/
│   │   ├── health.py               # GET /health
│   │   └── v1/
│   │       ├── routes.py           # Agrega todos los routers
│   │       ├── plans.py
│   │       ├── tenants.py
│   │       ├── clients.py
│   │       ├── contracts.py        # Contracts + Steps + Fields + Options + Templates
│   │       ├── submissions.py      # Submissions (tenant) + Public wizard
│   │       ├── ai_import.py
│   │       └── test.py             # Endpoints de ejemplo
│   ├── schemas/
│   │   ├── plan.py
│   │   ├── tenant.py
│   │   ├── client.py
│   │   ├── contract.py
│   │   ├── submission.py
│   │   └── ai_import.py
│   └── utils/
│       ├── file_upload.py          # save_upload() / save_uploads()
│       ├── pagination.py           # PaginationDep
│       └── response.py             # ApiResponse[T], success(), paginated(), empty()
├── docs/
│   └── database/
│       └── schema.sql              # DDL completo (MariaDB)
├── uploads/                        # Archivos temporales (.gitkeep)
├── main.py
├── pyproject.toml
└── .env.example
```

---

## Modelo de Datos (resumen)

```
subscription_plans          Planes del SaaS (free, starter, pro, enterprise)
tenants                     Empresas/clientes del SaaS
tenant_subscriptions        Historial de suscripciones por tenant

users                       Usuarios internos del tenant (admin, editor, viewer)
clients                     Destinatarios de contratos (no tienen acceso al panel)

contracts                   Definición del contrato (molde del formulario)
contract_steps              Pasos del wizard
contract_fields             Campos de cada paso (text, select, file, signature…)
field_options               Opciones para campos select/radio/checkbox
contract_templates          Versiones del documento HTML/Jinja2

contract_submissions        Instancia de contrato en proceso de llenado
submission_field_values     Valores ingresados por el cliente
submission_files            Archivos subidos durante el wizard
submission_signatures       Firmas digitales (PNG del canvas)
generated_documents         Documentos finales generados (PDF/DOCX)

ai_import_jobs              Jobs de análisis de documentos con IA
```

Vistas disponibles:
- `v_active_contracts` — Contratos activos con conteo de steps y campos
- `v_submission_summary` — Submissions con info de contrato, cliente y documento
- `v_tenant_usage` — Uso de recursos por tenant (para validar límites del plan)
- `v_fields_with_options` — Campos con sus opciones serializadas en JSON

---

## Arquitectura: API Versionada

```
main.py
├── GET /health              ← sin versión, sin rate limiting
└── /api/v1  ─────────────── v1_app (create_versioned_app("v1"))
    ├── GET  /docs
    ├── GET  /redoc
    ├── /plans/...
    ├── /tenants/...
    ├── /clients/...
    ├── /contracts/...
    ├── /submissions/...
    ├── /public/submissions/...  ← sin auth, acceso por token
    └── /ai/import/...
```

---

## Patrones de Uso

### Respuestas estándar

```python
from app.utils.response import ApiResponse, success, paginated, empty

return success(data=obj)
return success(data=obj, message="Creado exitosamente")
return paginated(items, total=total, pagination=pagination)
return empty("Eliminado exitosamente")
```

### Errores

```python
from app.exceptions import AppHttpException

raise AppHttpException("Contrato no encontrado", 404, {"contract_id": contract_id})
```

### Paginación

```python
from app.utils.pagination import PaginationDep

@router.get("/", response_model=ApiResponse[list[ItemOut]])
async def list_items(pagination: PaginationDep):
    items = model.find_all(limit=pagination.size, offset=pagination.offset)
    return paginated(items, total=model.count(), pagination=pagination)
```

### File upload

```python
from app.utils.file_upload import save_upload
from pathlib import Path

file_info = await save_upload(file, allowed_types=["image/png"], max_size_mb=5)
# file_info: {"path": "uploads/...", "original_name": "...", "content_type": "...", "size": N}
```

---

## Comandos de Referencia

```bash
# Desarrollo
uv run uvicorn main:app --reload
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8080

# Dependencias
uv add <paquete>
uv remove <paquete>
uv sync

# Migraciones (Alembic)
uv run alembic revision --autogenerate -m "descripción"
uv run alembic upgrade head
uv run alembic downgrade -1
uv run alembic current
uv run alembic history
```

---

## Tecnologías

- **[FastAPI](https://fastapi.tiangolo.com/)** — Framework web moderno y rápido
- **[SQLAlchemy 2.0](https://docs.sqlalchemy.org/)** — Pool de conexiones y ORM (Alembic)
- **[Alembic](https://alembic.sqlalchemy.org/)** — Migraciones de base de datos
- **[Pydantic v2](https://docs.pydantic.dev/)** — Validación y serialización
- **[slowapi](https://github.com/laurentS/slowapi)** — Rate limiting
- **[MariaDB 10.6+](https://mariadb.org/)** — Base de datos principal
- **[uv](https://github.com/astral-sh/uv)** — Gestor de paquetes ultrarrápido
- **[Ruff](https://docs.astral.sh/ruff/)** — Linter y formateador
- **Python 3.13+**
