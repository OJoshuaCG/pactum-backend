# Guía de Inicio Rápido

Esta guía te lleva desde cero hasta tener el proyecto corriendo con todas sus funcionalidades.

## Requisitos Previos

- **Python 3.13+** — `python --version`
- **Git** — para clonar el repositorio
- **uv** — gestor de paquetes (se instala en el paso 1)
- **Base de datos** — SQLite (incluido), MySQL/MariaDB 5.7+, o PostgreSQL (opcionales)

---

## Paso 1: Instalar uv

```bash
# Linux / macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Verificar
uv --version
```

## Paso 2: Clonar el Proyecto

```bash
git clone <url-de-tu-repositorio>
cd fastapi-template
```

**Si inicias un proyecto nuevo desde esta plantilla:**

```bash
rm -rf .git
git init
git add .
git commit -m "Initial commit from fastapi-template"
```

## Paso 3: Instalar Dependencias

```bash
uv sync
```

`uv sync` crea automáticamente `.venv/` e instala todo lo declarado en `pyproject.toml`.

## Paso 4: Configurar Variables de Entorno

```bash
cp .env.example .env
```

Editar `.env` con tus valores. Variables mínimas para arrancar:

```env
# Aplicación
APP_ENV=development
APP_NAME="Mi Proyecto"
SECRET_KEY=genera_una_clave_aqui

# Base de datos (SQLite por defecto — no requiere configuración extra)
DB_ENGINE=sqlite
DB_NAME=development

# CORS — cambia * por tus orígenes en producción
CORS_ORIGINS=*
```

**Generar SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### Referencia completa de variables

```env
# ======= Application =======
APP_ENV=development          # development | production
APP_NAME="FastAPI Project"   # Nombre que aparece en los docs de Swagger
SECRET_KEY=...               # Clave secreta para JWT y cifrado

# ======= Logger =======
LOGGER_LEVEL=INFO                        # DEBUG | INFO | WARNING | ERROR
LOGGER_MIDDLEWARE_ENABLED=True           # Activar/desactivar logging de requests
LOGGER_MIDDLEWARE_SHOW_HEADERS=False     # Mostrar headers en logs
LOGGER_MIDDLEWARE_SHOW_QUERY_PARAMS=True # Mostrar query params en logs
LOGGER_MIDDLEWARE_SHOW_BODY=True         # Mostrar body en logs
LOGGER_MIDDLEWARE_SHOW_PATH_PARAMS=True  # False = reemplaza URL con template de ruta
LOGGER_EXCEPTIONS_ENABLED=False         # Loguear excepciones capturadas

# ======= Docs =======
DOCS_ENABLED=True            # False = desactiva /docs, /redoc y /openapi.json

# ======= Rate Limiting =======
RATE_LIMIT_DEFAULT=100/minute  # Límite global por IP. Formato: {n}/{second|minute|hour|day}

# ======= Pagination =======
PAGINATION_MAX_SIZE=50       # Máx items/página. Hard cap en código: 200.

# ======= Request Size =======
REQUEST_MAX_SIZE_MB=10       # Tamaño máximo del body en MB (POST, PUT, PATCH)

# ======= CORS =======
# Orígenes separados por coma.
# IMPORTANTE: "*" es incompatible con allow_credentials=True en browsers.
# En producción: https://app.com,https://admin.app.com
CORS_ORIGINS=*

# ======= Database =======
DB_ENGINE=sqlite             # sqlite | mysql+pymysql | postgresql+psycopg2
DB_HOST=localhost
DB_USER=username
DB_PASS=password
DB_NAME=database
DB_PORT=3306
```

## Paso 5: Configurar Base de Datos

### Opción A — SQLite (recomendado para desarrollo)

No requiere instalación adicional. Solo asegúrate de tener en `.env`:

```env
DB_ENGINE=sqlite
DB_NAME=development
```

```bash
uv run alembic upgrade head
```

### Opción B — MySQL / MariaDB

```bash
# Crear base de datos
mysql -u root -p -e "
  CREATE DATABASE nombre_bd CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
  CREATE USER 'usuario'@'localhost' IDENTIFIED BY 'contraseña';
  GRANT ALL PRIVILEGES ON nombre_bd.* TO 'usuario'@'localhost';
  FLUSH PRIVILEGES;
"
```

En `.env`:
```env
DB_ENGINE=mysql+pymysql
DB_HOST=localhost
DB_USER=usuario
DB_PASS=contraseña
DB_NAME=nombre_bd
DB_PORT=3306
```

```bash
uv run alembic upgrade head
```

### Opción C — PostgreSQL

```bash
uv add psycopg2-binary
```

En `.env`:
```env
DB_ENGINE=postgresql+psycopg2
DB_HOST=localhost
DB_USER=usuario
DB_PASS=contraseña
DB_NAME=nombre_bd
DB_PORT=5432
```

## Paso 6: Ejecutar

```bash
# Desarrollo con hot-reload
uv run uvicorn main:app --reload

# Puerto y host específicos
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8080

# Producción (múltiples workers)
uv run uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Paso 7: Verificar

| URL | Qué verificar |
|---|---|
| `http://localhost:8000/health` | Retorna `{"status": "ok", ...}` |
| `http://localhost:8000/api/v1/docs` | Swagger UI de v1 |
| `http://localhost:8000/api/v1/test/ping` | Retorna `{"data": {"message": "pong!"}}` |

**Ejemplo de log en consola (si LOGGER_MIDDLEWARE_ENABLED=True):**
```
2026-03-08 10:30:15 [INFO] a1b2c3d4 | Host: 127.0.0.1 | Request: GET /api/v1/test/ping
2026-03-08 10:30:15 [INFO] a1b2c3d4 | Host: 127.0.0.1 | Response: GET /api/v1/test/ping | Status: 200 | Duration: 0.003s
```

---

## Solución de Problemas

### `ModuleNotFoundError: No module named 'app'`

```bash
# Siempre usar uv run
uv run uvicorn main:app --reload
# No: python main.py
```

### `Access denied for user ...` (MySQL)

Verificar que `.env` tenga los valores correctos y que el usuario tenga permisos en la BD.

### `Can't locate revision identified by '...'` (Alembic)

```bash
uv run alembic stamp head   # Marcar estado actual
uv run alembic upgrade head # Aplicar migraciones
```

### Puerto 8000 en uso

```bash
# Linux / macOS
lsof -ti:8000 | xargs kill -9

# Windows (PowerShell)
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process
```

---

## Paso 8: Primer Usuario Admin

El sistema es **multitenant**: los usuarios pertenecen a un tenant. Para crear el primer admin necesitas:
1. Un tenant registrado en la BD (ver flujo en el siguiente paso)
2. El script `scripts/seed_admin.py`

```bash
# Desarrollo local
uv run python scripts/seed_admin.py

# En Docker
docker compose exec api python scripts/seed_admin.py
```

El script muestra los tenants disponibles e interactivamente solicita: ID del tenant, email, nombre completo y contraseña.

> **Nota de seguridad**: el script usa `PBKDF2-SHA256` (stdlib). Al implementar autenticación JWT con `passlib[bcrypt]`, actualizar `hash_password()` en el script para usar `bcrypt.hash(password)`.

---

## Flujo de Uso de la API

La API cubre el ciclo completo de vida de un contrato dinámico. El flujo correcto es:

```
[1] Planes ──► [2] Tenant ──► [3] Suscripción ──► [4] Admin (seed)
                                                         │
                    ┌────────────────────────────────────┘
                    ▼
[5] Clientes ──► [6] Contrato ──► [7] Steps/Fields/Template ──► [8] Activar
                                                                      │
                    ┌─────────────────────────────────────────────────┘
                    ▼
[9] Submission ──► [10] Wizard público (cliente) ──► [11] Generar documento
```

### Fase 1 — Configuración de plataforma

> Estos pasos se hacen una sola vez para configurar la plataforma.

**1. Crear planes de suscripción** — `POST /api/v1/plans/`

```json
{
  "name": "starter",
  "price_monthly": 29.99,
  "price_yearly": 299.99,
  "max_users": 5,
  "max_contracts": 10,
  "max_submissions": 500,
  "max_storage_mb": 1024,
  "features": {"ai_import": false, "custom_branding": false}
}
```

Crea los planes antes de registrar tenants. Sugerencia: `free`, `starter`, `pro`, `enterprise`.

**2. Crear un tenant** — `POST /api/v1/tenants/`

```json
{
  "name": "Empresa Demo S.A.",
  "slug": "empresa-demo",
  "email": "contacto@empresademo.com"
}
```

El `slug` es el identificador único del tenant en URLs. Debe ser único globalmente.

**3. Suscribir el tenant a un plan** — `POST /api/v1/tenants/{tenant_id}/subscribe`

```json
{
  "plan_id": 1,
  "billing_cycle": "monthly"
}
```

Sin suscripción activa, los límites del plan no se pueden validar (`v_tenant_usage`).

**4. Crear el primer admin** — usar `scripts/seed_admin.py` (ver paso anterior).

---

### Fase 2 — Operaciones del tenant

**5. Registrar clientes** — `POST /api/v1/clients/`

Los clientes son los **destinatarios** de los contratos. No tienen acceso al panel.

```json
{
  "tenant_id": 1,
  "full_name": "Juan Pérez",
  "email": "juan@ejemplo.com",
  "phone": "+52 55 1234 5678"
}
```

**6. Crear un contrato** — `POST /api/v1/contracts/`

El contrato define la **estructura del wizard** (es el molde, no el documento final).

```json
{
  "tenant_id": 1,
  "name": "Contrato de Servicios",
  "slug": "contrato-servicios",
  "description": "Contrato estándar para prestación de servicios"
}
```

El contrato se crea en estado `draft`. Solo los contratos `active` reciben submissions.

**7. Construir el wizard (steps, fields, template)**

Agregar pasos — `POST /api/v1/contracts/{id}/steps`:

```json
{"title": "Datos personales", "description": "Información del contratante", "order": 1}
```

Agregar campos a cada paso — `POST /api/v1/contracts/{id}/steps/{step_id}/fields`:

```json
{
  "label": "Nombre completo",
  "variable_name": "nombre_completo",
  "field_type": "text",
  "is_required": true,
  "order": 1
}
```

Tipos disponibles: `text`, `textarea`, `number`, `date`, `select`, `radio`, `checkbox`, `file`, `signature`.

Para `select`, `radio` o `checkbox`, agregar opciones — `POST .../fields/{field_id}/options`:

```json
{"label": "Persona física", "value": "fisica", "order": 1}
```

> El `variable_name` debe ser **único dentro del contrato** y se usa como placeholder en el template: `{{ nombre_completo }}`.

Subir el template HTML/Jinja2 — `POST /api/v1/contracts/{id}/templates`:

```json
{
  "content": "<html><body><p>Yo, {{ nombre_completo }}, acepto los términos...</p></body></html>",
  "notes": "Versión 1"
}
```

**8. Activar el contrato** — `PATCH /api/v1/contracts/{id}/status`

```json
{"status": "active"}
```

Estados: `draft → active → archived` (unidireccional, solo `active` acepta submissions).

---

### Fase 3 — Ciclo de vida de una submission

**9. Crear submission** — `POST /api/v1/submissions/`

La submission es la **instancia de llenado** de un contrato para un cliente. Genera un `access_token`.

```json
{
  "tenant_id": 1,
  "contract_id": 1,
  "client_id": 1,
  "expires_at": "2026-12-31T23:59:59"
}
```

La respuesta incluye el `access_token` (64 chars hex) que se comparte con el cliente.

**10. El cliente llena el wizard** — endpoints públicos (sin auth)

Ver el formulario:
```http
GET /api/v1/public/submissions/{access_token}
```

Guardar valores de cada paso:
```http
POST /api/v1/public/submissions/{access_token}/steps/{step_number}
Body: {"values": {"nombre_completo": "Juan Pérez", "fecha": "2026-04-04"}}
```

Subir archivos:
```http
POST /api/v1/public/submissions/{access_token}/files/{field_id}
Content-Type: multipart/form-data  →  field: file
```

Guardar firma digital (PNG del canvas):
```http
POST /api/v1/public/submissions/{access_token}/signatures/{field_id}
Content-Type: multipart/form-data  →  field: file
```

Completar el wizard:
```http
POST /api/v1/public/submissions/{access_token}/complete
```

**11. Generar el documento final** — `POST /api/v1/submissions/{id}/documents/generate`

```json
{"format": "pdf", "notes": "Generado tras completar wizard"}
```

El sistema renderiza el template HTML con los valores de la submission (Jinja2) y registra el documento.

---

### Resumen de módulos y orden de uso

| # | Módulo | Prefijo | Quién lo usa |
|---|---|---|---|
| 1 | Plans | `POST /api/v1/plans/` | Super admin (una vez) |
| 2 | Tenants | `POST /api/v1/tenants/` | Super admin |
| 3 | Subscribe | `POST /api/v1/tenants/{id}/subscribe` | Super admin |
| 4 | Admin | `scripts/seed_admin.py` | Super admin |
| 5 | Clients | `POST /api/v1/clients/` | Admin del tenant |
| 6 | Contracts | `POST /api/v1/contracts/` | Admin / Editor |
| 7 | Steps + Fields + Templates | `POST /api/v1/contracts/{id}/steps` ... | Admin / Editor |
| 8 | Activar contrato | `PATCH /api/v1/contracts/{id}/status` | Admin |
| 9 | Submissions | `POST /api/v1/submissions/` | Admin / Editor |
| 10 | Wizard público | `/api/v1/public/submissions/{token}` | Cliente final |
| 11 | Generar doc | `POST /api/v1/submissions/{id}/documents/generate` | Sistema / Admin |

Documentación interactiva completa en: `http://localhost:8000/api/v1/docs`

---

## Próximos Pasos

1. Leer [Estructura del Proyecto](project-structure.md)
2. Entender el [Versionado de API](features/api-versioning.md)
3. Ver cómo usar las [Respuestas Estándar](features/response-format.md)
4. Consultar [Despliegue con Docker](docker-deployment.md) para producción
5. Agregar tus propios modelos y endpoints
