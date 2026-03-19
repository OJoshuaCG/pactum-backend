-- =============================================================================
-- Dynamic Contracts SaaS — Database Schema
-- Engine: MariaDB 10.6+ / MySQL 8.0+
-- Charset: utf8mb4 / Collation: utf8mb4_unicode_ci
-- =============================================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;


-- =============================================================================
-- BLOQUE 1: PLATAFORMA / MULTITENANCY
-- =============================================================================

-- Planes de suscripción disponibles en la plataforma
CREATE TABLE subscription_plans (
    id              TINYINT UNSIGNED    NOT NULL AUTO_INCREMENT,
    name            VARCHAR(50)         NOT NULL,                   -- free, starter, pro, enterprise
    price_monthly   DECIMAL(10,2)       NOT NULL DEFAULT 0.00,
    price_yearly    DECIMAL(10,2)       NOT NULL DEFAULT 0.00,
    max_users       SMALLINT UNSIGNED   NOT NULL DEFAULT 1,         -- usuarios por tenant
    max_contracts   SMALLINT UNSIGNED   NOT NULL DEFAULT 3,         -- contratos activos
    max_submissions INT UNSIGNED        NOT NULL DEFAULT 50,        -- submissions/mes
    max_storage_mb  INT UNSIGNED        NOT NULL DEFAULT 100,       -- almacenamiento total MB
    features        JSON                NULL,                       -- feature flags adicionales
    is_active       BOOLEAN             NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMP           NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP           NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_plan_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- Empresas / tenants que usan la plataforma
CREATE TABLE tenants (
    id              INT UNSIGNED        NOT NULL AUTO_INCREMENT,
    name            VARCHAR(150)        NOT NULL,
    slug            VARCHAR(80)         NOT NULL,                   -- identificador URL-friendly, único
    email           VARCHAR(255)        NOT NULL,                   -- email principal del tenant
    logo_path       VARCHAR(500)        NULL,
    settings        JSON                NULL,                       -- branding: colores, fuentes, dominio custom
    status          ENUM('active','suspended','cancelled')
                                        NOT NULL DEFAULT 'active',
    created_at      TIMESTAMP           NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP           NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_tenant_slug  (slug),
    UNIQUE KEY uq_tenant_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- Suscripciones activas e históricas de cada tenant
CREATE TABLE tenant_subscriptions (
    id              INT UNSIGNED        NOT NULL AUTO_INCREMENT,
    tenant_id       INT UNSIGNED        NOT NULL,
    plan_id         TINYINT UNSIGNED    NOT NULL,
    status          ENUM('active','cancelled','past_due','trialing')
                                        NOT NULL DEFAULT 'trialing',
    billing_cycle   ENUM('monthly','yearly')
                                        NOT NULL DEFAULT 'monthly',
    started_at      TIMESTAMP           NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at      TIMESTAMP           NULL,
    cancelled_at    TIMESTAMP           NULL,
    created_at      TIMESTAMP           NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP           NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_subscription_tenant (tenant_id),
    CONSTRAINT fk_sub_tenant FOREIGN KEY (tenant_id) REFERENCES tenants (id) ON DELETE CASCADE,
    CONSTRAINT fk_sub_plan   FOREIGN KEY (plan_id)   REFERENCES subscription_plans (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- =============================================================================
-- BLOQUE 2: USUARIOS DEL SISTEMA (empleados/admins del tenant)
-- =============================================================================

-- Usuarios internos de cada tenant (admins, editores, etc.)
CREATE TABLE users (
    id                  INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    tenant_id           INT UNSIGNED    NOT NULL,
    email               VARCHAR(255)    NOT NULL,
    password_hash       VARCHAR(255)    NOT NULL,
    full_name           VARCHAR(150)    NOT NULL,
    role                ENUM('admin','editor','viewer')
                                        NOT NULL DEFAULT 'viewer',
    is_active           BOOLEAN         NOT NULL DEFAULT TRUE,
    email_verified_at   TIMESTAMP       NULL,
    last_login_at       TIMESTAMP       NULL,
    created_at          TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    -- Email único dentro del mismo tenant
    UNIQUE KEY uq_user_email_tenant (tenant_id, email),
    KEY idx_user_tenant (tenant_id),
    CONSTRAINT fk_user_tenant FOREIGN KEY (tenant_id) REFERENCES tenants (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- =============================================================================
-- BLOQUE 3: CLIENTES (usuarios finales que completan contratos)
-- =============================================================================

-- Clientes registrados por el tenant (no son usuarios del sistema)
CREATE TABLE clients (
    id          INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    tenant_id   INT UNSIGNED    NOT NULL,
    email       VARCHAR(255)    NOT NULL,
    full_name   VARCHAR(150)    NOT NULL,
    phone       VARCHAR(30)     NULL,
    metadata    JSON            NULL,                       -- datos extra: dirección, RFC, etc.
    created_at  TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_client_email_tenant (tenant_id, email),
    KEY idx_client_tenant (tenant_id),
    CONSTRAINT fk_client_tenant FOREIGN KEY (tenant_id) REFERENCES tenants (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- =============================================================================
-- BLOQUE 4: CONSTRUCTOR DE CONTRATOS (definición del formulario)
-- =============================================================================

-- Definición de un contrato (el "molde" del formulario wizard)
CREATE TABLE contracts (
    id          INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    tenant_id   INT UNSIGNED    NOT NULL,
    created_by  INT UNSIGNED    NOT NULL,
    name        VARCHAR(200)    NOT NULL,
    description TEXT            NULL,
    slug        VARCHAR(100)    NOT NULL,               -- URL pública: /c/{tenant_slug}/{contract_slug}
    status      ENUM('draft','active','archived')
                                NOT NULL DEFAULT 'draft',
    settings    JSON            NULL,                   -- config: expiración por defecto, redireccionamiento, etc.
    created_at  TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_contract_slug_tenant (tenant_id, slug),
    KEY idx_contract_tenant  (tenant_id),
    KEY idx_contract_created_by (created_by),
    CONSTRAINT fk_contract_tenant     FOREIGN KEY (tenant_id)  REFERENCES tenants (id) ON DELETE CASCADE,
    CONSTRAINT fk_contract_created_by FOREIGN KEY (created_by) REFERENCES users   (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- Pasos (steps) dentro del wizard de un contrato
CREATE TABLE contract_steps (
    id          INT UNSIGNED        NOT NULL AUTO_INCREMENT,
    contract_id INT UNSIGNED        NOT NULL,
    name        VARCHAR(150)        NOT NULL,
    description TEXT                NULL,
    icon        VARCHAR(50)         NULL,               -- icono para UI (ej. "upload", "user", "pen")
    sort_order  SMALLINT UNSIGNED   NOT NULL DEFAULT 0,
    created_at  TIMESTAMP           NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP           NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_step_contract (contract_id),
    CONSTRAINT fk_step_contract FOREIGN KEY (contract_id) REFERENCES contracts (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- Campos individuales dentro de un paso
CREATE TABLE contract_fields (
    id                  INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    step_id             INT UNSIGNED    NOT NULL,
    -- variable_name es el placeholder en el template: {{variable_name}}
    -- debe ser único dentro del contrato (no del step)
    variable_name       VARCHAR(100)    NOT NULL,
    label               VARCHAR(200)    NOT NULL,
    placeholder         VARCHAR(300)    NULL,
    help_text           VARCHAR(500)    NULL,
    field_type          ENUM(
                            'text','number','email','phone','date',
                            'select','radio','checkbox','textarea',
                            'file','signature'
                        )               NOT NULL,
    is_required         BOOLEAN         NOT NULL DEFAULT FALSE,
    -- Reglas de validación: {min, max, regex, allowed_types, max_size_mb, min_date, max_date}
    validation_rules    JSON            NULL,
    sort_order          SMALLINT UNSIGNED NOT NULL DEFAULT 0,
    created_at          TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_field_step (step_id),
    CONSTRAINT fk_field_step FOREIGN KEY (step_id) REFERENCES contract_steps (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Índice para garantizar variable_name único por contrato
-- Se implementa a nivel de aplicación al crear el campo (query al contrato padre)


-- Opciones para campos de tipo select, radio y checkbox
CREATE TABLE field_options (
    id          INT UNSIGNED        NOT NULL AUTO_INCREMENT,
    field_id    INT UNSIGNED        NOT NULL,
    label       VARCHAR(200)        NOT NULL,
    value       VARCHAR(200)        NOT NULL,
    sort_order  SMALLINT UNSIGNED   NOT NULL DEFAULT 0,
    PRIMARY KEY (id),
    KEY idx_option_field (field_id),
    CONSTRAINT fk_option_field FOREIGN KEY (field_id) REFERENCES contract_fields (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- =============================================================================
-- BLOQUE 5: TEMPLATE DEL CONTRATO (contenido del documento)
-- =============================================================================

-- Cuerpo del documento con variables {{placeholder}}
-- Se versiona para mantener historial y auditoría
CREATE TABLE contract_templates (
    id          INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    contract_id INT UNSIGNED    NOT NULL,
    created_by  INT UNSIGNED    NOT NULL,
    -- Contenido HTML/Jinja2 con variables {{variable_name}}
    content     LONGTEXT        NOT NULL,
    version     SMALLINT UNSIGNED NOT NULL DEFAULT 1,
    -- Solo un template puede ser el actual por contrato
    is_current  BOOLEAN         NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_template_contract (contract_id),
    KEY idx_template_current  (contract_id, is_current),
    CONSTRAINT fk_template_contract    FOREIGN KEY (contract_id) REFERENCES contracts (id) ON DELETE CASCADE,
    CONSTRAINT fk_template_created_by  FOREIGN KEY (created_by)  REFERENCES users     (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- =============================================================================
-- BLOQUE 6: EJECUCIÓN DE CONTRATOS (submissions)
-- =============================================================================

-- Instancia de un contrato siendo completado por un cliente
CREATE TABLE contract_submissions (
    id              INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    tenant_id       INT UNSIGNED    NOT NULL,
    contract_id     INT UNSIGNED    NOT NULL,
    -- Snapshot del template usado al momento de crear la submission
    template_id     INT UNSIGNED    NOT NULL,
    -- Usuario del tenant que generó/envió el link (nullable: puede ser generado automáticamente)
    sent_by         INT UNSIGNED    NULL,
    -- Cliente vinculado (nullable: puede rellenarse tras completar el formulario)
    client_id       INT UNSIGNED    NULL,
    -- Token de acceso público para que el cliente llene el formulario sin autenticarse
    access_token    CHAR(64)        NOT NULL,
    status          ENUM('pending','in_progress','completed','expired','cancelled')
                                    NOT NULL DEFAULT 'pending',
    -- Índice del step actual (1-based)
    current_step    TINYINT UNSIGNED NOT NULL DEFAULT 1,
    -- Datos del cliente capturados durante la submission (o precargados)
    client_email    VARCHAR(255)    NULL,
    client_name     VARCHAR(150)    NULL,
    -- Control de acceso temporal
    expires_at      TIMESTAMP       NULL,
    submitted_at    TIMESTAMP       NULL,
    -- Auditoría de origen
    ip_address      VARCHAR(45)     NULL,           -- soporta IPv4 e IPv6
    user_agent      VARCHAR(500)    NULL,
    created_at      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_submission_token (access_token),
    KEY idx_submission_tenant    (tenant_id),
    KEY idx_submission_contract  (contract_id),
    KEY idx_submission_client    (client_id),
    KEY idx_submission_status    (tenant_id, status),
    CONSTRAINT fk_submission_tenant   FOREIGN KEY (tenant_id)   REFERENCES tenants              (id),
    CONSTRAINT fk_submission_contract FOREIGN KEY (contract_id) REFERENCES contracts            (id),
    CONSTRAINT fk_submission_template FOREIGN KEY (template_id) REFERENCES contract_templates   (id),
    CONSTRAINT fk_submission_sent_by  FOREIGN KEY (sent_by)     REFERENCES users                (id) ON DELETE SET NULL,
    CONSTRAINT fk_submission_client   FOREIGN KEY (client_id)   REFERENCES clients              (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- Valores ingresados por el cliente para cada campo del formulario
CREATE TABLE submission_field_values (
    id              INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    submission_id   INT UNSIGNED    NOT NULL,
    field_id        INT UNSIGNED    NOT NULL,
    -- Valor en texto. Para checkbox múltiple: JSON array ["op1","op2"]
    value           TEXT            NULL,
    created_at      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    -- Un campo solo puede tener un valor por submission
    UNIQUE KEY uq_submission_field  (submission_id, field_id),
    KEY idx_field_value_submission  (submission_id),
    CONSTRAINT fk_field_value_submission FOREIGN KEY (submission_id) REFERENCES contract_submissions (id) ON DELETE CASCADE,
    CONSTRAINT fk_field_value_field      FOREIGN KEY (field_id)      REFERENCES contract_fields      (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- Archivos subidos por el cliente durante la submission
CREATE TABLE submission_files (
    id              INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    submission_id   INT UNSIGNED    NOT NULL,
    field_id        INT UNSIGNED    NOT NULL,
    original_name   VARCHAR(255)    NOT NULL,
    stored_path     VARCHAR(500)    NOT NULL,
    mime_type       VARCHAR(100)    NOT NULL,
    size_bytes      INT UNSIGNED    NOT NULL,
    created_at      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_file_submission (submission_id),
    CONSTRAINT fk_file_submission FOREIGN KEY (submission_id) REFERENCES contract_submissions (id) ON DELETE CASCADE,
    CONSTRAINT fk_file_field      FOREIGN KEY (field_id)      REFERENCES contract_fields      (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- Firmas digitales capturadas durante la submission (canvas PNG)
CREATE TABLE submission_signatures (
    id              INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    submission_id   INT UNSIGNED    NOT NULL,
    field_id        INT UNSIGNED    NOT NULL,
    image_path      VARCHAR(500)    NOT NULL,           -- ruta del PNG almacenado
    ip_address      VARCHAR(45)     NULL,
    signed_at       TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    -- Una firma por campo por submission
    UNIQUE KEY uq_signature_field (submission_id, field_id),
    KEY idx_signature_submission (submission_id),
    CONSTRAINT fk_signature_submission FOREIGN KEY (submission_id) REFERENCES contract_submissions (id) ON DELETE CASCADE,
    CONSTRAINT fk_signature_field      FOREIGN KEY (field_id)      REFERENCES contract_fields      (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- =============================================================================
-- BLOQUE 7: DOCUMENTOS GENERADOS
-- =============================================================================

-- Documentos finales generados (PDF / Word) de cada submission completada
CREATE TABLE generated_documents (
    id              INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    submission_id   INT UNSIGNED    NOT NULL,
    tenant_id       INT UNSIGNED    NOT NULL,
    format          ENUM('pdf','docx') NOT NULL DEFAULT 'pdf',
    stored_path     VARCHAR(500)    NOT NULL,
    size_bytes      INT UNSIGNED    NOT NULL DEFAULT 0,
    generated_at    TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_document_submission (submission_id),
    KEY idx_document_tenant     (tenant_id),
    CONSTRAINT fk_document_submission FOREIGN KEY (submission_id) REFERENCES contract_submissions (id) ON DELETE CASCADE,
    CONSTRAINT fk_document_tenant     FOREIGN KEY (tenant_id)     REFERENCES tenants              (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- =============================================================================
-- BLOQUE 8: IMPORTACIÓN CON IA
-- =============================================================================

-- Trabajos de análisis de documentos existentes mediante IA
CREATE TABLE ai_import_jobs (
    id                  INT UNSIGNED    NOT NULL AUTO_INCREMENT,
    tenant_id           INT UNSIGNED    NOT NULL,
    requested_by        INT UNSIGNED    NOT NULL,
    original_file_path  VARCHAR(500)    NOT NULL,
    original_file_name  VARCHAR(255)    NOT NULL,
    mime_type           VARCHAR(100)    NOT NULL,
    status              ENUM('pending','processing','completed','failed')
                                        NOT NULL DEFAULT 'pending',
    -- Contrato creado a partir de la sugerencia de IA (nullable hasta completarse)
    result_contract_id  INT UNSIGNED    NULL,
    -- JSON con la estructura sugerida por la IA: steps, fields, template
    ai_suggestion       JSON            NULL,
    error_message       TEXT            NULL,
    started_at          TIMESTAMP       NULL,
    completed_at        TIMESTAMP       NULL,
    created_at          TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_ai_job_tenant (tenant_id),
    KEY idx_ai_job_status (status),
    CONSTRAINT fk_ai_job_tenant     FOREIGN KEY (tenant_id)          REFERENCES tenants   (id) ON DELETE CASCADE,
    CONSTRAINT fk_ai_job_user       FOREIGN KEY (requested_by)       REFERENCES users     (id),
    CONSTRAINT fk_ai_job_contract   FOREIGN KEY (result_contract_id) REFERENCES contracts (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


SET FOREIGN_KEY_CHECKS = 1;


-- =============================================================================
-- VISTAS
-- =============================================================================

-- Vista: contratos activos con conteo de steps y campos por tenant
CREATE OR REPLACE VIEW v_active_contracts AS
SELECT
    c.id                                AS contract_id,
    c.tenant_id,
    t.name                              AS tenant_name,
    c.name                              AS contract_name,
    c.slug                              AS contract_slug,
    c.description,
    c.status,
    COUNT(DISTINCT cs.id)               AS step_count,
    COUNT(DISTINCT cf.id)               AS field_count,
    ct.id                               AS current_template_id,
    c.created_at
FROM contracts c
JOIN tenants t
    ON t.id = c.tenant_id
LEFT JOIN contract_steps cs
    ON cs.contract_id = c.id
LEFT JOIN contract_fields cf
    ON cf.step_id = cs.id
LEFT JOIN contract_templates ct
    ON ct.contract_id = c.id AND ct.is_current = TRUE
WHERE c.status = 'active'
GROUP BY
    c.id, c.tenant_id, t.name, c.name, c.slug,
    c.description, c.status, ct.id, c.created_at;


-- Vista: resumen de submissions con info del contrato, cliente y documento generado
CREATE OR REPLACE VIEW v_submission_summary AS
SELECT
    s.id                                AS submission_id,
    s.tenant_id,
    s.contract_id,
    c.name                              AS contract_name,
    c.slug                              AS contract_slug,
    s.client_id,
    COALESCE(cl.full_name, s.client_name)   AS client_name,
    COALESCE(cl.email,     s.client_email)  AS client_email,
    s.status,
    s.current_step,
    (
        SELECT COUNT(*)
        FROM contract_steps
        WHERE contract_id = s.contract_id
    )                                   AS total_steps,
    s.expires_at,
    s.submitted_at,
    s.created_at,
    gd.id                               AS document_id,
    gd.format                           AS document_format,
    gd.stored_path                      AS document_path,
    gd.generated_at                     AS document_generated_at
FROM contract_submissions s
JOIN contracts c
    ON c.id = s.contract_id
LEFT JOIN clients cl
    ON cl.id = s.client_id
LEFT JOIN generated_documents gd
    ON gd.submission_id = s.id;


-- Vista: uso de recursos por tenant (para validar límites del plan)
CREATE OR REPLACE VIEW v_tenant_usage AS
SELECT
    t.id                                AS tenant_id,
    t.name                              AS tenant_name,
    t.status,
    sp.name                             AS plan_name,
    sp.max_contracts,
    sp.max_submissions,
    sp.max_storage_mb,
    sp.max_users,
    COUNT(DISTINCT u.id)                AS current_users,
    COUNT(DISTINCT c.id)                AS active_contracts,
    (
        SELECT COUNT(*)
        FROM contract_submissions cs
        WHERE cs.tenant_id = t.id
          AND cs.created_at >= DATE_FORMAT(NOW(), '%Y-%m-01')
    )                                   AS submissions_this_month,
    COALESCE((
        SELECT ROUND(SUM(sf.size_bytes) / 1048576.0, 2)
        FROM contract_submissions cs
        JOIN submission_files sf ON sf.submission_id = cs.id
        WHERE cs.tenant_id = t.id
    ), 0)                               AS storage_used_mb
FROM tenants t
LEFT JOIN tenant_subscriptions ts
    ON ts.tenant_id = t.id AND ts.status = 'active'
LEFT JOIN subscription_plans sp
    ON sp.id = ts.plan_id
LEFT JOIN users u
    ON u.tenant_id = t.id AND u.is_active = TRUE
LEFT JOIN contracts c
    ON c.tenant_id = t.id AND c.status = 'active'
GROUP BY
    t.id, t.name, t.status, sp.name,
    sp.max_contracts, sp.max_submissions, sp.max_storage_mb, sp.max_users;


-- Vista: campos con sus opciones serializadas (útil para renderizar formularios)
CREATE OR REPLACE VIEW v_fields_with_options AS
SELECT
    cf.id                               AS field_id,
    cf.step_id,
    cs.contract_id,
    cf.variable_name,
    cf.label,
    cf.placeholder,
    cf.help_text,
    cf.field_type,
    cf.is_required,
    cf.validation_rules,
    cf.sort_order,
    JSON_ARRAYAGG(
        IF(fo.id IS NULL, NULL,
            JSON_OBJECT(
                'id',    fo.id,
                'label', fo.label,
                'value', fo.value,
                'sort',  fo.sort_order
            )
        )
    )                                   AS options
FROM contract_fields cf
JOIN contract_steps cs
    ON cs.id = cf.step_id
LEFT JOIN field_options fo
    ON fo.field_id = cf.id
GROUP BY
    cf.id, cf.step_id, cs.contract_id, cf.variable_name,
    cf.label, cf.placeholder, cf.help_text, cf.field_type,
    cf.is_required, cf.validation_rules, cf.sort_order;
