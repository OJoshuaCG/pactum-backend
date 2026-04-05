"""
Script de entorno de Alembic.

Usa el engine singleton de app.core.session, garantizando que Alembic
y la aplicación compartan exactamente la misma configuración de BD.
"""

from logging.config import fileConfig

from alembic import context

# Engine compartido con la aplicación
from app.core.session import engine

# Base con todos los modelos ORM registrados
# CRÍTICO: todos los modelos deben estar importados en app/models/__init__.py
from app.models import Base

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Migraciones en modo offline (genera SQL sin conectarse)."""
    context.configure(
        url=str(engine.url),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Migraciones en modo online (conecta directamente a la BD)."""
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
