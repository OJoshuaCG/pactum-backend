#!/usr/bin/env python3
"""
Seed script — Crea el primer usuario admin de un tenant.

Uso:
    uv run python scripts/seed_admin.py

Requisitos previos:
    1. La base de datos debe estar disponible y con las migraciones aplicadas.
    2. El .env debe estar configurado con las credenciales de la BD.
    3. Debe existir al menos un tenant en la tabla tenants.

Variables de entorno necesarias (vía .env):
    DB_HOST, DB_USER, DB_PASS, DB_NAME, DB_PORT, DB_ENGINE
"""

import hashlib
import os
import secrets
import sys
from pathlib import Path

# Agregar el directorio raíz al path para importar los módulos de la app
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Cargar .env antes de importar cualquier módulo de la app
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass  # dotenv es opcional si las variables ya están en el entorno


def hash_password(password: str) -> str:
    """
    Hash de contraseña con PBKDF2-SHA256 usando solo stdlib de Python.

    Formato: pbkdf2_sha256$<iterations>$<salt>$<hash_b64>

    Nota: cuando se implemente la autenticación JWT con passlib/bcrypt,
    migrar los hashes usando: passlib.hash.bcrypt.hash(password)
    """
    import base64
    salt = secrets.token_hex(16)
    iterations = 260_000
    key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations,
    )
    hash_b64 = base64.b64encode(key).decode("utf-8")
    return f"pbkdf2_sha256${iterations}${salt}${hash_b64}"


def get_tenants(db):
    """Lista los tenants disponibles."""
    return db.execute_query("SELECT id, name, email FROM tenants ORDER BY id", fetchone=False)


def create_admin(db, tenant_id: int, email: str, full_name: str, password: str) -> dict:
    """Inserta el usuario admin en la base de datos."""
    # Verificar que el tenant existe
    tenant = db.execute_query(
        "SELECT id, name FROM tenants WHERE id = :id",
        {"id": tenant_id},
        fetchone=True,
    )
    if not tenant:
        print(f"Error: No existe el tenant con id={tenant_id}")
        sys.exit(1)

    # Verificar que el email no esté en uso para ese tenant
    existing = db.execute_query(
        "SELECT id FROM users WHERE tenant_id = :tid AND email = :email",
        {"tid": tenant_id, "email": email},
        fetchone=True,
    )
    if existing:
        print(f"Error: El email '{email}' ya está registrado en el tenant {tenant_id}.")
        sys.exit(1)

    password_hash = hash_password(password)

    result = db.execute_query(
        """
        INSERT INTO users (tenant_id, email, password_hash, full_name, role, is_active)
        VALUES (:tenant_id, :email, :password_hash, :full_name, 'admin', TRUE)
        """,
        {
            "tenant_id": tenant_id,
            "email": email,
            "password_hash": password_hash,
            "full_name": full_name,
        },
    )

    user = db.execute_query(
        "SELECT id, tenant_id, email, full_name, role FROM users WHERE id = LAST_INSERT_ID()",
        fetchone=True,
    )
    return user


def main():
    # Importar Database después de cargar el .env
    from app.core.database import Database
    from app.core.environments import DB_HOST, DB_NAME, DB_PASS, DB_PORT, DB_USER

    db = Database(DB_NAME, DB_USER, DB_PASS, DB_HOST, DB_PORT)

    print("=" * 55)
    print("  Dynamic Contracts — Seed: Primer Usuario Admin")
    print("=" * 55)

    # Mostrar tenants disponibles
    tenants = get_tenants(db)
    if not tenants:
        print("\nNo hay tenants registrados.")
        print("Crea primero un tenant con POST /api/v1/tenants/\n")
        sys.exit(1)

    print("\nTenants disponibles:")
    for t in tenants:
        print(f"  [{t['id']}] {t['name']} — {t['email']}")

    # Solicitar datos
    print()
    try:
        tenant_id = int(input("Ingresa el ID del tenant: ").strip())
        email = input("Email del admin: ").strip()
        full_name = input("Nombre completo: ").strip()

        import getpass
        password = getpass.getpass("Contraseña: ")
        password_confirm = getpass.getpass("Confirmar contraseña: ")
    except (KeyboardInterrupt, EOFError):
        print("\nCancelado.")
        sys.exit(0)

    if not email or not full_name or not password:
        print("Error: Todos los campos son requeridos.")
        sys.exit(1)

    if password != password_confirm:
        print("Error: Las contraseñas no coinciden.")
        sys.exit(1)

    if len(password) < 8:
        print("Error: La contraseña debe tener al menos 8 caracteres.")
        sys.exit(1)

    # Crear admin
    user = create_admin(db, tenant_id, email, full_name, password)

    print("\n✓ Usuario admin creado exitosamente:")
    print(f"  ID:       {user['id']}")
    print(f"  Tenant:   {user['tenant_id']}")
    print(f"  Email:    {user['email']}")
    print(f"  Nombre:   {user['full_name']}")
    print(f"  Rol:      {user['role']}")
    print()
    print("Nota: el hash de contraseña usa PBKDF2-SHA256.")
    print("Al implementar autenticación JWT, migrar a bcrypt con passlib.")
    print()


if __name__ == "__main__":
    main()
