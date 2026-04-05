# Plan de Frontend — Dynamic Contracts

> Documento técnico para el equipo de frontend.
> Describe las vistas recomendadas, los endpoints que consume cada una, el formato exacto de peticiones y respuestas, y las consideraciones de UX relevantes.

---

## 1. Contexto del Proyecto

**Dynamic Contracts** es una plataforma SaaS multitenant para la creación y firma de contratos digitales dinámicos.

**Actores del sistema:**

| Actor | Descripción |
|---|---|
| **Admin de plataforma** | Gestiona planes y tenants. Accede a rutas de administración. |
| **Admin/Editor del tenant** | Crea contratos, configura wizards, envía links a clientes. |
| **Viewer del tenant** | Solo puede ver contratos y submissions. |
| **Cliente (público)** | Recibe un link con token, llena el wizard sin autenticarse. |

**Flujo principal:**
```
Tenant Admin
  1. Crea contrato (draft)
  2. Configura pasos y campos
  3. Escribe el template del documento
  4. Publica el contrato (draft → active)
  5. Genera submission → obtiene access_token
  6. Comparte URL al cliente: /wizard/{token}

Cliente (sin auth)
  7. Abre el link
  8. Llena el wizard paso a paso (campos, archivos, firmas)
  9. Envía el formulario

Sistema
  10. Genera documento PDF/DOCX
```

---

## 2. Convenciones de la API

### Base URL
```
http://localhost:8000/api/v1
```

### Formato de respuesta exitosa (siempre)

Todos los endpoints exitosos devuelven un objeto con la siguiente estructura:

```json
// Respuesta con datos simples
{
  "data": { ... }
}

// Respuesta con datos simples + mensaje
{
  "data": { ... },
  "message": "Creado exitosamente"
}

// Respuesta paginada
{
  "data": [ ... ],
  "pagination": {
    "page": 1,
    "size": 20,
    "total": 150,
    "pages": 8,
    "has_next": true,
    "has_prev": false
  }
}

// Respuesta sin datos (DELETE, acciones void)
{
  "message": "Eliminado exitosamente"
}
```

### Formato de error (siempre)

```json
{
  "detail": {
    "msg": "Descripción legible del error",
    "type": "AppHttpException | RequestValidationError | RateLimitExceeded"
  }
}
```

Los códigos HTTP siguen el estándar: `200`, `201`, `204`, `400`, `404`, `409`, `410`, `422`, `429`.

### Paginación

Los endpoints de lista aceptan query params:
```
?page=1&size=20
```
Máximo 50 items por página por defecto. Responden con el objeto `pagination` descrito arriba.

### Tipos de datos importantes

| Campo | Tipo en API | Notas |
|---|---|---|
| `id` | `integer` | Siempre presente en respuestas |
| `created_at`, `updated_at` | `string` ISO 8601 | Ej: `"2025-03-27T14:00:00"` |
| `access_token` | `string` (64 hex chars) | Nunca exponer en URL visible |
| `features`, `settings`, `metadata`, `validation_rules`, `ai_suggestion` | `object \| null` | JSON libre |
| `status` | `string` enum | Ver cada recurso |

---

## 3. Vistas Recomendadas

---

### VISTA 1 — Página de Planes (Pública)
**Ruta sugerida:** `/plans`

Presenta los planes de suscripción disponibles para que un nuevo tenant elija y se registre.

#### Endpoint

**`GET /plans/`**
- **Descripción:** Lista todos los planes activos ordenados por precio.
- **Path params:** ninguno
- **Query params:** ninguno
- **Body:** ninguno

**Respuesta exitosa `200`:**
```json
{
  "data": [
    {
      "id": 1,
      "name": "free",
      "price_monthly": 0.00,
      "price_yearly": 0.00,
      "max_users": 1,
      "max_contracts": 3,
      "max_submissions": 50,
      "max_storage_mb": 100,
      "features": { "ai_import": false, "custom_domain": false },
      "is_active": true,
      "created_at": "2025-01-01T00:00:00",
      "updated_at": "2025-01-01T00:00:00"
    }
  ]
}
```

#### Elementos UI recomendados
- **Cards de precios** en fila horizontal: un card por plan con sus límites y precio.
- Toggle mensual/anual que cambie los precios mostrados (`price_monthly` vs `price_yearly`).
- Badge "Más popular" para el plan recomendado (hardcodeado en frontend).
- El campo `features` es un JSON libre — renderizar como lista de checkmarks.
- Botón "Empezar" que lleve al registro del tenant.

---

### VISTA 2 — Registro de Tenant (Onboarding)
**Ruta sugerida:** `/register`

Formulario de alta de un nuevo tenant en la plataforma.

#### Endpoint

**`POST /tenants/`**
- **Body** (`application/json`):

| Campo | Tipo | Requerido | Validación |
|---|---|---|---|
| `name` | `string` | Sí | 1–150 chars |
| `slug` | `string` | Sí | 1–80 chars, solo `a-z`, `0-9`, `-` |
| `email` | `string` (email) | Sí | formato email válido |
| `logo_path` | `string \| null` | No | URL o ruta |
| `settings` | `object \| null` | No | JSON libre |

**Ejemplo de body:**
```json
{
  "name": "Empresa ABC",
  "slug": "empresa-abc",
  "email": "admin@empresa.com"
}
```

**Respuesta exitosa `201`:**
```json
{
  "data": {
    "id": 5,
    "name": "Empresa ABC",
    "slug": "empresa-abc",
    "email": "admin@empresa.com",
    "logo_path": null,
    "settings": null,
    "status": "active",
    "created_at": "...",
    "updated_at": "..."
  },
  "message": "Tenant creado exitosamente"
}
```

**Errores posibles:**
- `409` — El slug ya está en uso.
- `409` — El email ya está registrado.
- `422` — Campos inválidos (formato email, slug con caracteres no permitidos).

#### Elementos UI recomendados
- Campo `slug` con auto-generación desde `name` (reemplazar espacios por guiones, lowercase, sin caracteres especiales).
- Mostrar preview de URL: `tudominio.com/{slug}`.
- Validación en tiempo real del slug (solo `a-z0-9-`).

---

### VISTA 3 — Dashboard del Tenant
**Ruta sugerida:** `/dashboard`

Panel principal con métricas de uso del tenant.

#### Endpoints

**`GET /tenants/{tenant_id}/usage`**
- **Path params:** `tenant_id` (integer)
- **Query params:** ninguno
- **Body:** ninguno

**Respuesta exitosa `200`:**
```json
{
  "data": {
    "tenant_id": 5,
    "tenant_name": "Empresa ABC",
    "status": "active",
    "plan_name": "starter",
    "max_contracts": 10,
    "max_submissions": 200,
    "max_storage_mb": 500,
    "max_users": 5,
    "current_users": 3,
    "active_contracts": 4,
    "submissions_this_month": 47,
    "storage_used_mb": 124.5
  }
}
```

**`GET /submissions/?tenant_id={id}&page=1&size=5`**
- Últimas 5 submissions para el widget de actividad reciente.

**`GET /contracts/?tenant_id={id}&status=active&page=1&size=5`**
- Contratos activos recientes.

#### Elementos UI recomendados
- **4 tarjetas de métricas** con barra de progreso (usado vs límite del plan):
  - Contratos activos: `active_contracts / max_contracts`
  - Submissions este mes: `submissions_this_month / max_submissions`
  - Almacenamiento: `storage_used_mb / max_storage_mb` (convertir a GB si > 1024)
  - Usuarios: `current_users / max_users`
- Banner de alerta si alguna métrica supera el 80% del límite.
- Tabla de últimas submissions con status (badge de color por estado).
- Accesos directos: "Crear contrato", "Ver submissions".

---

### VISTA 4 — Gestión de Contratos (Lista)
**Ruta sugerida:** `/contracts`

Lista de todos los contratos del tenant con filtros por estado.

#### Endpoints

**`GET /contracts/`**
- **Query params:**

| Param | Tipo | Requerido | Valores |
|---|---|---|---|
| `tenant_id` | `integer` | Sí | ID del tenant |
| `status` | `string` | No | `draft`, `active`, `archived` |
| `page` | `integer` | No | default 1 |
| `size` | `integer` | No | default 20 |

**Respuesta exitosa `200`:**
```json
{
  "data": [
    {
      "id": 1,
      "tenant_id": 5,
      "created_by": 2,
      "name": "Contrato de Servicios",
      "description": "...",
      "slug": "contrato-servicios",
      "status": "active",
      "settings": null,
      "created_at": "...",
      "updated_at": "..."
    }
  ],
  "pagination": { "page": 1, "size": 20, "total": 12, "pages": 1, "has_next": false, "has_prev": false }
}
```

#### Elementos UI recomendados
- Tabs o filtros de estado: `Todos`, `Borrador`, `Activos`, `Archivados`.
- Badge de color por `status`: gris (draft), verde (active), amarillo (archived).
- Cada fila con acciones: **Editar** (ir al builder), **Ver submissions**, **Cambiar estado**, **Eliminar** (solo draft/archived).
- Botón principal "Crear contrato".
- Búsqueda local por nombre.

---

### VISTA 5 — Constructor de Contratos (Builder)
**Ruta sugerida:** `/contracts/{contract_id}/builder`

Editor visual del contrato: pasos, campos y template. Es la vista más compleja del panel.

Se recomienda dividir en **3 tabs o secciones**:
1. **Pasos & Campos** — árbol de steps con sus fields
2. **Template** — editor del documento
3. **Configuración** — nombre, slug, settings, estado

#### 5.1 — Crear / Editar Contrato

**`POST /contracts/`** — Crear
- **Body:**

| Campo | Tipo | Requerido | Validación |
|---|---|---|---|
| `tenant_id` | `integer` | Sí | |
| `created_by` | `integer` | Sí | ID del usuario |
| `name` | `string` | Sí | 1–200 chars |
| `description` | `string \| null` | No | |
| `slug` | `string` | Sí | 1–100 chars, `a-z0-9-` |
| `settings` | `object \| null` | No | |

**Respuesta `201`:** objeto `ContractOut` en `data`.

**`PUT /contracts/{contract_id}`** — Editar
- **Path params:** `contract_id` (integer)
- **Body** (todos opcionales, solo enviar lo que cambia):

| Campo | Tipo |
|---|---|
| `name` | `string` |
| `description` | `string \| null` |
| `settings` | `object \| null` |

**Respuesta `200`:** objeto `ContractOut` actualizado en `data`.

**`PATCH /contracts/{contract_id}/status`** — Cambiar estado
- **Body:**

| Campo | Tipo | Valores |
|---|---|---|
| `status` | `string` | `draft`, `active`, `archived` |

**Respuesta `200`:** objeto `ContractOut` con nuevo status.

**Errores al publicar (draft→active):**
- `422` — "El contrato debe tener un template antes de publicarse."
- `422` — "El contrato debe tener al menos un paso antes de publicarse."

#### 5.2 — Gestión de Pasos

**`GET /contracts/{contract_id}/steps`**
- **Path params:** `contract_id` (integer)
- **Body:** ninguno

**Respuesta `200`:**
```json
{
  "data": [
    {
      "id": 1,
      "contract_id": 1,
      "name": "Datos Personales",
      "description": "Ingresa tus datos",
      "icon": "user",
      "sort_order": 0,
      "created_at": "...",
      "updated_at": "..."
    }
  ]
}
```

**`POST /contracts/{contract_id}/steps`** — Crear paso
- **Body:**

| Campo | Tipo | Requerido | Validación |
|---|---|---|---|
| `name` | `string` | Sí | 1–150 chars |
| `description` | `string \| null` | No | |
| `icon` | `string \| null` | No | nombre de ícono, ej. `"user"`, `"file"`, `"pen"` |
| `sort_order` | `integer` | No | default 0 |

**`PUT /contracts/{contract_id}/steps/{step_id}`** — Editar paso
- Mismo body que crear, todos los campos opcionales.

**`PUT /contracts/{contract_id}/steps/reorder`** — Reordenar pasos
- **Body:**
```json
{
  "steps": [
    { "step_id": 3, "sort_order": 0 },
    { "step_id": 1, "sort_order": 1 },
    { "step_id": 2, "sort_order": 2 }
  ]
}
```

**`DELETE /contracts/{contract_id}/steps/{step_id}`**
- Elimina el paso y **todos sus campos** (cascada en BD).

#### 5.3 — Gestión de Campos

**`GET /contracts/{contract_id}/steps/{step_id}/fields`**
- **Respuesta `200`:** lista de campos, cada uno incluye `options: []`:
```json
{
  "data": [
    {
      "id": 1,
      "step_id": 1,
      "variable_name": "nombre_completo",
      "label": "Nombre completo",
      "placeholder": "Ej. Juan Pérez",
      "help_text": "Como aparece en tu INE",
      "field_type": "text",
      "is_required": true,
      "validation_rules": { "min": 2, "max": 150 },
      "sort_order": 0,
      "options": [],
      "created_at": "...",
      "updated_at": "..."
    }
  ]
}
```

**Tipos de campo disponibles (`field_type`):**

| Valor | Descripción |
|---|---|
| `text` | Texto libre de una línea |
| `number` | Número (entero o decimal) |
| `email` | Email con validación de formato |
| `phone` | Teléfono |
| `date` | Fecha con date picker |
| `select` | Dropdown de una opción |
| `radio` | Radio buttons (una opción) |
| `checkbox` | Casillas múltiples (array de valores seleccionados) |
| `textarea` | Texto largo |
| `file` | Subida de archivo |
| `signature` | Firma digital en canvas |

**`POST /contracts/{contract_id}/steps/{step_id}/fields`** — Crear campo
- **Body:**

| Campo | Tipo | Requerido | Validación |
|---|---|---|---|
| `variable_name` | `string` | Sí | 1–100 chars, solo `a-z_`, `a-z0-9_` (sin mayúsculas), único por contrato |
| `label` | `string` | Sí | 1–200 chars |
| `placeholder` | `string \| null` | No | máx 300 chars |
| `help_text` | `string \| null` | No | máx 500 chars |
| `field_type` | `string` | Sí | uno de los tipos listados |
| `is_required` | `boolean` | No | default `false` |
| `validation_rules` | `object \| null` | No | `{min, max, regex, allowed_types, max_size_mb}` |
| `sort_order` | `integer` | No | default 0 |

**Errores:**
- `409` — "`variable_name` ya existe en este contrato."

**`PUT /contracts/{contract_id}/steps/{step_id}/fields/{field_id}`** — Editar campo
- No se puede cambiar `variable_name` (afectaría el template).
- Body igual al de crear, todos opcionales excepto `variable_name` que no se acepta.

**`DELETE /contracts/{contract_id}/steps/{step_id}/fields/{field_id}`**

#### 5.4 — Opciones de Campos (select, radio, checkbox)

Solo aplican cuando `field_type` es `select`, `radio` o `checkbox`.

**`GET /contracts/{contract_id}/steps/{step_id}/fields/{field_id}/options`**
```json
{
  "data": [
    { "id": 1, "field_id": 1, "label": "Persona Física", "value": "fisica", "sort_order": 0 }
  ]
}
```

**`POST .../options`** — Crear opción
- **Body:**

| Campo | Tipo | Requerido |
|---|---|---|
| `label` | `string` | Sí (1–200 chars) |
| `value` | `string` | Sí (1–200 chars) |
| `sort_order` | `integer` | No |

**`PUT .../options/{option_id}`** — Editar opción (mismos campos, opcionales)
**`DELETE .../options/{option_id}`** — Eliminar opción

#### 5.5 — Template del Documento

**`GET /contracts/{contract_id}/templates/current`**
```json
{
  "data": {
    "id": 3,
    "contract_id": 1,
    "created_by": 2,
    "content": "<p>Yo, {{nombre_completo}}, con RFC {{rfc}}...</p>",
    "version": 3,
    "is_current": true,
    "created_at": "..."
  }
}
```

**`GET /contracts/{contract_id}/templates`** — Historial de versiones
- Misma estructura, lista ordenada por `version DESC`.

**`POST /contracts/{contract_id}/templates`** — Guardar nueva versión
- **Body:**

| Campo | Tipo | Requerido | Notas |
|---|---|---|---|
| `created_by` | `integer` | Sí | ID del usuario que guarda |
| `content` | `string` | Sí | HTML con `{{variable_name}}` |

- Cada vez que se llama, crea una versión nueva (incrementa `version`) y desactiva la anterior.

**Respuesta `201`:** objeto `TemplateOut` con la nueva versión.

#### Elementos UI recomendados para el Builder
- **Panel izquierdo:** árbol de pasos con drag-and-drop para reordenar (llama a `PUT /steps/reorder`). Click en un paso expande sus campos.
- **Panel central:** formulario de edición del paso/campo seleccionado.
- **Panel derecho:** preview del formulario como lo verá el cliente.
- **Editor de template:** editor de texto enriquecido (WYSIWYG o modo código) que resalte las variables `{{variable_name}}`. Sidebar con lista de variables disponibles del contrato para insertar con click.
- Al guardar el template, hacer debounce de ~2s o botón explícito "Guardar versión".
- Indicador de `version` actual del template. Botón "Ver historial" → modal con lista de versiones anteriores (solo lectura).
- Botón "Publicar contrato" → llama a `PATCH /status` con `status: "active"`. Mostrar errores de validación (sin template o sin steps) con mensaje claro.

---

### VISTA 6 — Gestión de Submissions
**Ruta sugerida:** `/submissions`

Panel de control de todos los formularios enviados.

#### Endpoints

**`GET /submissions/`**
- **Query params:**

| Param | Tipo | Requerido | Valores posibles |
|---|---|---|---|
| `tenant_id` | `integer` | Sí | |
| `status` | `string` | No | `pending`, `in_progress`, `completed`, `expired`, `cancelled` |
| `contract_id` | `integer` | No | filtrar por contrato |
| `page` | `integer` | No | |
| `size` | `integer` | No | |

**Respuesta `200`:**
```json
{
  "data": [
    {
      "id": 1,
      "tenant_id": 5,
      "contract_id": 1,
      "template_id": 3,
      "sent_by": 2,
      "client_id": null,
      "access_token": "a1b2c3...64chars",
      "status": "in_progress",
      "current_step": 2,
      "client_email": "cliente@mail.com",
      "client_name": "Juan Pérez",
      "expires_at": "2025-04-15T00:00:00",
      "submitted_at": null,
      "ip_address": "192.168.1.1",
      "created_at": "...",
      "updated_at": "..."
    }
  ],
  "pagination": { ... }
}
```

**`GET /submissions/{submission_id}`** — Detalle con resumen completo
```json
{
  "data": {
    "submission_id": 1,
    "tenant_id": 5,
    "contract_id": 1,
    "contract_name": "Contrato de Servicios",
    "contract_slug": "contrato-servicios",
    "client_id": null,
    "client_name": "Juan Pérez",
    "client_email": "cliente@mail.com",
    "status": "completed",
    "current_step": 3,
    "total_steps": 3,
    "expires_at": "...",
    "submitted_at": "2025-03-27T14:30:00",
    "created_at": "...",
    "document_id": 1,
    "document_format": "pdf",
    "document_path": "documents/1/pdf",
    "document_generated_at": "..."
  }
}
```

**`POST /submissions/`** — Crear submission (generar link para cliente)
- **Body:**

| Campo | Tipo | Requerido | Notas |
|---|---|---|---|
| `tenant_id` | `integer` | Sí | |
| `contract_id` | `integer` | Sí | Debe estar en status `active` |
| `sent_by` | `integer \| null` | No | ID del usuario que envía |
| `client_id` | `integer \| null` | No | Si el cliente ya está registrado |
| `client_email` | `string \| null` | No | Email del destinatario |
| `client_name` | `string \| null` | No | Nombre del destinatario |
| `expires_at` | `string \| null` | No | ISO 8601, ej. `"2025-04-15T00:00:00"` |

**Respuesta `201`:**
```json
{
  "data": {
    "id": 10,
    "access_token": "a1b2...64chars",
    ...
  },
  "message": "Submission creada. Comparte el access_token con el cliente."
}
```

**Errores:**
- `404` — Contrato no encontrado.
- `422` — El contrato no está activo.
- `422` — El contrato no tiene template activo.

**`PATCH /submissions/{submission_id}/status`**
- **Query param:** `status` = `cancelled` o `expired`

**`GET /submissions/{submission_id}/files`**
**`GET /submissions/{submission_id}/documents`**

#### Elementos UI recomendados
- Filtros por estado (tabs con contadores).
- Barra de búsqueda por nombre/email del cliente.
- Columnas: cliente, contrato, estado (badge), paso actual (`current_step/total_steps`), fecha de envío, acciones.
- Botón "Nuevo envío" → modal o drawer:
  - Selector de contrato activo (dropdown)
  - Campos de cliente (email, nombre)
  - Fecha de expiración (date picker)
  - Al crear: mostrar el link generado con botón "Copiar" (`/wizard/{access_token}`)
- Vista detalle de submission:
  - Info del cliente, estado, timestamps.
  - Barra de progreso de pasos.
  - Botón "Descargar documento" (si está generado).
  - Sección de archivos subidos.
  - Botón "Cancelar" solo si status es `pending` o `in_progress`.

---

### VISTA 7 — Wizard Público (Cliente)
**Ruta sugerida:** `/wizard/{token}`

Esta es la vista que ve el **cliente final**. No requiere autenticación. Acceso único por token.

#### Flujo de estados

```
pending → (cliente abre link) → in_progress → (guarda cada paso) → (envía) → completed
                                                                              ↓
                                                                         (genera doc)
```

#### Endpoint inicial

**`GET /public/submissions/{token}`**
- **Path params:** `token` (string, 64 chars)
- **Body:** ninguno

**Respuesta `200`:**
```json
{
  "data": {
    "submission_id": 10,
    "contract_id": 1,
    "contract_name": "Contrato de Servicios",
    "status": "in_progress",
    "current_step": 1,
    "total_steps": 3,
    "expires_at": "2025-04-15T00:00:00"
  }
}
```

**Errores posibles (mostrar página de error específica):**
- `404` — "Enlace inválido o no encontrado."
- `410` — "Este enlace ha expirado." / "Este enlace ha sido cancelado." / "Este formulario ya fue completado."

#### Obtener campos del paso actual

Para renderizar los campos del paso actual, el frontend **debe tener los datos del contrato**. El enfoque recomendado es que el tenant pre-cargue la estructura del contrato. Si el frontend no tiene acceso al panel, puede obtener los campos con:

**`GET /contracts/{contract_id}/steps`** → obtiene la lista de pasos.
**`GET /contracts/{contract_id}/steps/{step_id}/fields`** → obtiene los campos con sus opciones.

> **Nota:** Estos endpoints son del panel de admin. Para producción, se recomienda crear un endpoint público adicional que devuelva la estructura completa del contrato dado un token de submission. Por ahora, el wizard puede obtenerlo con las rutas de admin o incluir la estructura en el payload de `GET /public/submissions/{token}`.

#### Guardar valores de un paso

**`POST /public/submissions/{token}/steps/{step_index}`**
- **Path params:**
  - `token` (string)
  - `step_index` (integer, 1-based)
- **Body** (`application/json`):

| Campo | Tipo | Requerido | Notas |
|---|---|---|---|
| `client_email` | `string` (email) \| null | No | Recopilar en primer paso |
| `client_name` | `string \| null` | No | Máx 150 chars |
| `values` | `array` | Sí | Lista de valores de campos |

Estructura del array `values`:
```json
{
  "client_email": "juan@mail.com",
  "client_name": "Juan Pérez",
  "values": [
    { "field_id": 1, "value": "Juan Pérez" },
    { "field_id": 2, "value": "ABCD123456EFG" },
    { "field_id": 3, "value": "fisica" },
    { "field_id": 4, "value": "[\"opcion1\",\"opcion2\"]" }
  ]
}
```

> **Nota para checkbox:** El valor debe ser un string JSON de array, ej. `"[\"opcion1\",\"opcion2\"]"`.
> **Nota para date:** El valor debe ser string ISO, ej. `"2025-03-27"`.
> **Nota para campos vacíos opcionales:** Enviar `"value": null`.

**Respuesta `200`:**
```json
{
  "data": {
    "id": 10,
    "status": "in_progress",
    "current_step": 2,
    ...
  },
  "message": "Paso 1 guardado"
}
```

Este endpoint es **idempotente**: llamarlo varias veces actualiza los valores sin duplicar.

#### Subir archivo (campo tipo `file`)

**`POST /public/submissions/{token}/files/{field_id}`**
- **Path params:** `token`, `field_id` (integer)
- **Body:** `multipart/form-data`
  - `file`: el archivo binario

**Respuesta `201`:**
```json
{
  "data": {
    "id": 1,
    "submission_id": 10,
    "field_id": 5,
    "original_name": "contrato_firmado.pdf",
    "stored_path": "uploads/abc123.pdf",
    "mime_type": "application/pdf",
    "size_bytes": 204800,
    "created_at": "..."
  },
  "message": "Archivo subido exitosamente"
}
```

#### Capturar firma digital (campo tipo `signature`)

**`POST /public/submissions/{token}/signatures/{field_id}`**
- **Path params:** `token`, `field_id` (integer)
- **Body:** `multipart/form-data`
  - `file`: imagen PNG del canvas de firma

**Respuesta `201`:**
```json
{
  "data": [
    {
      "id": 1,
      "submission_id": 10,
      "field_id": 6,
      "image_path": "uploads/sig_abc123.png",
      "ip_address": "...",
      "signed_at": "..."
    }
  ],
  "message": "Firma guardada exitosamente"
}
```

> Este endpoint es **upsert**: si ya existe una firma para ese campo, la reemplaza.

#### Completar el formulario

**`POST /public/submissions/{token}/complete`**
- **Path params:** `token`
- **Body:** ninguno

**Respuesta `200`:**
```json
{
  "data": {
    "id": 10,
    "status": "completed",
    "submitted_at": "2025-03-27T14:30:00",
    ...
  },
  "message": "Formulario completado exitosamente"
}
```

**Errores:**
- `410` — Submission expirada o cancelada.

#### Elementos UI recomendados para el Wizard

- **Header fijo** con nombre del contrato y barra de progreso por pasos (`current_step / total_steps`).
- **Indicador de pasos** (stepper horizontal o breadcrumb).
- **Renderizado dinámico de campos** según `field_type`:

| field_type | Componente |
|---|---|
| `text` | Input de texto |
| `number` | Input numérico |
| `email` | Input tipo email con validación |
| `phone` | Input con máscara de teléfono |
| `date` | Date picker |
| `textarea` | Textarea con contador de caracteres |
| `select` | Dropdown nativo o custom (opciones de `options[]`) |
| `radio` | Radio group (opciones de `options[]`) |
| `checkbox` | Checkbox group (opciones de `options[]`), valor como array JSON |
| `file` | Input file con drag-and-drop, preview del archivo cargado |
| `signature` | Canvas de dibujo libre con botón "Limpiar" |

- `label` como etiqueta del campo, `placeholder` como texto guía, `help_text` como texto de ayuda bajo el campo.
- `is_required: true` → marcar con asterisco y validar antes de avanzar.
- `validation_rules` contiene: `{min, max, regex, allowed_types, max_size_mb, min_date, max_date}` — aplicar validaciones.
- Botones: **Anterior** (no llama API, solo retrocede localmente) / **Siguiente** (llama `POST /steps/{n}` y avanza).
- Último paso: botón **Enviar formulario** → llama `POST /complete`.
- **Pantalla de éxito** tras completar con mensaje de confirmación.
- **Pantalla de error** para tokens inválidos/expirados/cancelados.
- Auto-guardado: guardar el paso al cambiar de campo (debounce 3s) o al perder foco.

---

### VISTA 8 — Clientes
**Ruta sugerida:** `/clients`

Directorio de clientes del tenant.

#### Endpoints

**`GET /clients/`**
- **Query params:**

| Param | Tipo | Requerido |
|---|---|---|
| `tenant_id` | `integer` | Sí |
| `page` | `integer` | No |
| `size` | `integer` | No |

**Respuesta `200`:**
```json
{
  "data": [
    {
      "id": 1,
      "tenant_id": 5,
      "email": "cliente@mail.com",
      "full_name": "Juan Pérez",
      "phone": "+52 55 1234 5678",
      "metadata": { "rfc": "JUAP800101ABC", "direccion": "..." },
      "created_at": "...",
      "updated_at": "..."
    }
  ],
  "pagination": { ... }
}
```

**`GET /clients/{client_id}`**

**`POST /clients/`** — Registrar cliente
- **Body:**

| Campo | Tipo | Requerido | Validación |
|---|---|---|---|
| `tenant_id` | `integer` | Sí | |
| `email` | `string` (email) | Sí | único por tenant |
| `full_name` | `string` | Sí | 1–150 chars |
| `phone` | `string \| null` | No | máx 30 chars |
| `metadata` | `object \| null` | No | JSON libre |

**`PUT /clients/{client_id}`** — Actualizar (mismos campos opcionales)
**`DELETE /clients/{client_id}`**

#### Elementos UI recomendados
- Tabla paginada con búsqueda por nombre/email.
- Click en cliente → panel lateral (drawer) o modal con detalle y submissions asociadas.
- `metadata` es JSON libre — mostrar como lista de key-value.

---

### VISTA 9 — Importación con IA
**Ruta sugerida:** `/ai-import`

Permite subir un contrato existente (PDF, DOCX, TXT) y el sistema sugiere la estructura del wizard.

#### Endpoints

**`GET /ai/import/`**
- **Query params:** `tenant_id` (integer, requerido), `page`, `size`

**Respuesta `200`:**
```json
{
  "data": [
    {
      "id": 1,
      "tenant_id": 5,
      "requested_by": 2,
      "original_file_name": "contrato_original.pdf",
      "mime_type": "application/pdf",
      "status": "completed",
      "result_contract_id": 8,
      "ai_suggestion": {
        "steps": [ ... ],
        "fields": [ ... ],
        "template": "..."
      },
      "error_message": null,
      "started_at": "...",
      "completed_at": "...",
      "created_at": "...",
      "updated_at": "..."
    }
  ],
  "pagination": { ... }
}
```

**`GET /ai/import/{job_id}`** — Polling del estado del job

**Estados del job:** `pending` → `processing` → `completed` / `failed`

**`POST /ai/import/`** — Iniciar importación
- **Query params:**

| Param | Tipo | Requerido |
|---|---|---|
| `tenant_id` | `integer` | Sí |
| `requested_by` | `integer` | Sí (ID del usuario) |

- **Body:** `multipart/form-data`
  - `file`: documento PDF, DOCX o TXT (máx 20 MB)

**Tipos MIME aceptados:**
- `application/pdf`
- `application/msword`
- `application/vnd.openxmlformats-officedocument.wordprocessingml.document`
- `text/plain`

**Respuesta `201`:**
```json
{
  "data": {
    "id": 5,
    "status": "pending",
    ...
  },
  "message": "Job de importación creado. El análisis comenzará en breve."
}
```

#### Elementos UI recomendados
- **Zona de drop** para subir el archivo con validación de tipo y tamaño.
- Tras crear el job: polling automático cada 3–5 segundos a `GET /ai/import/{id}` hasta que `status` sea `completed` o `failed`.
- Spinner con estado: "Analizando documento..." durante `processing`.
- Si `completed`: mostrar `ai_suggestion` (pasos y campos detectados) como preview editable antes de crear el contrato.
- Si `failed`: mostrar `error_message` con opción de reintentar.
- Tabla de jobs anteriores con sus estados.

---

### VISTA 10 — Configuración del Tenant
**Ruta sugerida:** `/settings`

Perfil del tenant, suscripción actual y cambio de plan.

#### Endpoints

**`GET /tenants/{tenant_id}`** — Datos del tenant
**`PUT /tenants/{tenant_id}`** — Actualizar datos

Body de actualización (todos opcionales):

| Campo | Tipo | Notas |
|---|---|---|
| `name` | `string` | 1–150 chars |
| `email` | `string` (email) | |
| `logo_path` | `string \| null` | URL del logo |
| `settings` | `object \| null` | branding: colores, fuente, dominio custom |
| `status` | `string` | `active`, `suspended`, `cancelled` |

**`GET /tenants/{tenant_id}/subscription`** — Suscripción activa

```json
{
  "data": {
    "id": 3,
    "tenant_id": 5,
    "plan_id": 2,
    "plan_name": "starter",
    "status": "active",
    "billing_cycle": "monthly",
    "started_at": "...",
    "expires_at": null,
    "cancelled_at": null
  }
}
```

**`POST /tenants/{tenant_id}/subscribe`** — Cambiar de plan

Body:

| Campo | Tipo | Requerido | Valores |
|---|---|---|---|
| `plan_id` | `integer` | Sí | ID del plan |
| `billing_cycle` | `string` | No | `monthly` (default) o `yearly` |

**`GET /tenants/{tenant_id}/usage`** — Uso actual vs límites

**`GET /plans/`** — Para mostrar los planes disponibles al cambiar

#### Elementos UI recomendados
- Tab **Perfil**: formulario con nombre, email, logo (subida de imagen).
- Tab **Suscripción**: card con plan actual, ciclo, fechas. Botón "Cambiar plan" → modal con cards de planes y toggle mensual/anual.
- Tab **Uso**: barras de progreso por recurso (igual que en dashboard).

---

### VISTA 11 — Gestión de Usuarios del Tenant
**Ruta sugerida:** `/users`

> **Nota:** El módulo de usuarios existe en la BD pero no tiene endpoints propios en v1 aún (usa `user_model.py` y `user_controller.py` existentes). El equipo backend deberá crear `app/routes/v1/users.py` siguiendo el mismo patrón del resto. Los campos del usuario en BD son:

| Campo | Tipo | Notas |
|---|---|---|
| `id` | integer | |
| `tenant_id` | integer | |
| `email` | string | único por tenant |
| `password_hash` | string | nunca exponer en respuesta |
| `full_name` | string | |
| `role` | enum | `admin`, `editor`, `viewer` |
| `is_active` | boolean | |
| `email_verified_at` | timestamp \| null | |
| `last_login_at` | timestamp \| null | |

#### Elementos UI recomendados
- Tabla de usuarios con rol (badge de color), estado activo/inactivo.
- Botón "Invitar usuario" → modal con email, nombre y rol.
- Menú de acciones: cambiar rol, desactivar, eliminar.

---

## 4. Elementos y Librerías Transversales Recomendados

### Componentes esenciales

| Necesidad | Descripción |
|---|---|
| **Editor de texto enriquecido** | Para el template del contrato (soportar HTML con resaltado de `{{variables}}`). Debe poder insertar variables desde una lista. |
| **Canvas de firma** | Para el campo `signature`: área libre de dibujo táctil/mouse, exportar como PNG (`canvas.toDataURL("image/png")`). |
| **Date picker** | Para campos `date` y `expires_at`. Soportar rangos mínimo/máximo desde `validation_rules`. |
| **Drag and drop** | Para reordenar pasos del wizard (llamar a `PUT /steps/reorder`). |
| **Uploader de archivos** | Con drag-and-drop, preview, validación de tipo MIME y tamaño. |
| **Paginación** | Componente genérico que lea el objeto `pagination` de la API. |
| **Toast / Notificaciones** | Para mensajes de éxito y error de las operaciones API. |
| **Modal / Drawer** | Para formularios de creación/edición sin cambiar de vista. |
| **Badge de estado** | Colores por estado: pending=gris, in_progress=azul, completed=verde, expired/cancelled=rojo, draft=gris, active=verde, archived=amarillo. |

### Manejo de errores API

Siempre leer `error.detail.msg` para mostrar al usuario. Casos comunes:

| Código | Acción recomendada |
|---|---|
| `400` | Mostrar mensaje de error en el formulario |
| `404` | Mostrar página "no encontrado" |
| `409` | Marcar campo en conflicto (ej. email en uso) |
| `410` | Mostrar página de estado especial (expirado, cancelado, completado) |
| `422` | Mostrar errores de validación campo por campo |
| `429` | Toast "Demasiadas solicitudes, espera un momento" |
| `5xx` | Toast genérico de error del servidor |

### Gestión de estado

Datos que conviene mantener en memoria/caché durante la sesión:
- `tenant_id` actual (de contexto de auth o localStorage)
- Estructura del contrato activo en el builder (para evitar re-fetch constante)
- `access_token` de la submission al crearla (para mostrar el link)

### Paginación — uso estándar

```
GET /clients/?tenant_id=5&page=2&size=20
```

Usar el objeto `pagination` para renderizar controles:
```
page: 2, size: 20, total: 47, pages: 3, has_next: true, has_prev: true
```

### Upload de firma — flujo técnico

1. Renderizar `<canvas>` con eventos mouse/touch.
2. Al enviar el paso, exportar: `canvas.toDataURL("image/png")` → convertir a `Blob`.
3. Crear `FormData` con el Blob como campo `file`.
4. `POST /public/submissions/{token}/signatures/{field_id}` con `Content-Type: multipart/form-data`.

### Upload de archivos — flujo técnico

1. Input de archivo o zona de drop.
2. Validar tipo MIME y tamaño en el cliente antes de enviar.
3. `POST /public/submissions/{token}/files/{field_id}` con `Content-Type: multipart/form-data`, campo `file`.
4. Mostrar `original_name` y `size_bytes` en preview tras subir.

---

## 5. Flujos de Integración Críticos

### Flujo A — Crear y publicar un contrato nuevo

```
1. POST /contracts/             → contract_id
2. POST /contracts/{id}/steps   → step_id (repetir por cada paso)
3. POST /contracts/{id}/steps/{sid}/fields  → field_id (repetir)
4. POST /contracts/{id}/templates           → versión 1 del template
5. PATCH /contracts/{id}/status { status: "active" }
```

### Flujo B — Enviar contrato a cliente

```
1. POST /submissions/ { contract_id, tenant_id, client_email, expires_at }
   → recibir access_token
2. Construir URL: https://tuapp.com/wizard/{access_token}
3. Copiar/compartir URL por email
```

### Flujo C — Cliente llena el wizard

```
1. GET /public/submissions/{token}         → validar estado, obtener total_steps
2. GET /contracts/{id}/steps               → estructura de pasos
3. GET /contracts/{id}/steps/{sid}/fields  → campos del paso actual
4. (por cada paso) POST /public/submissions/{token}/steps/{n} { values: [...] }
5. (si hay archivo) POST /public/submissions/{token}/files/{field_id}   multipart
6. (si hay firma)   POST /public/submissions/{token}/signatures/{field_id} multipart
7. POST /public/submissions/{token}/complete
```

### Flujo D — Polling del job de IA

```
1. POST /ai/import/?tenant_id=X&requested_by=Y  (multipart con archivo)
   → job_id, status: "pending"
2. Cada 4 segundos: GET /ai/import/{job_id}
   → si status = "processing": continuar polling
   → si status = "completed": mostrar ai_suggestion, detener polling
   → si status = "failed": mostrar error_message, detener polling
```

---

## 6. Consideraciones de Seguridad para el Frontend

- El `access_token` de las submissions es la única credencial de acceso del cliente. **Nunca loguearlo ni almacenarlo en lugares inseguros.**
- Los endpoints `/public/submissions/...` no requieren autenticación — son los únicos que deben ser accesibles sin token de auth del panel.
- El resto de endpoints (`/contracts`, `/submissions`, `/clients`, etc.) en producción requerirán un JWT en el header `Authorization: Bearer {token}`.
- El campo `password_hash` de usuarios **nunca debe mostrarse** en ninguna respuesta del frontend.
- Las rutas de admin (`/plans/all`, `DELETE /tenants/{id}`) deben protegerse con verificación de rol en el frontend además del backend.
