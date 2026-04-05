"""
Sesión SQLAlchemy — singleton para toda la aplicación.

Un único engine y SessionLocal compartidos entre todos los modelos ORM
y Alembic. Evita crear/destruir engines por request (antipatrón del
Database helper anterior).

Uso en modelos:
    from app.core.session import get_db

    with get_db() as session:
        obj = session.get(MyModel, obj_id)
"""

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.environments import DB_ENGINE, DB_HOST, DB_NAME, DB_PASS, DB_PORT, DB_USER

# ── URL de conexión ────────────────────────────────────────────────────────────
# SQLite tiene formato de URL distinto: sqlite:///path/to/file.db
# MySQL/MariaDB/PostgreSQL: engine://user:pass@host:port/dbname
if DB_ENGINE == "sqlite":
    _DB_URL = f"sqlite:///{DB_NAME}.db"
else:
    _DB_URL = f"{DB_ENGINE}://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

_connect_args: dict = {}
if "mysql" in DB_ENGINE or "mariadb" in DB_ENGINE:
    _connect_args = {
        "charset": "utf8mb4",
        "init_command": "SET NAMES utf8mb4 COLLATE utf8mb4_general_ci",
    }

# ── Engine (singleton) ─────────────────────────────────────────────────────────
# SQLite no soporta pool_size/max_overflow de la misma manera
_engine_kwargs: dict = {"connect_args": _connect_args}
if DB_ENGINE != "sqlite":
    _engine_kwargs.update({"pool_size": 10, "max_overflow": 20, "pool_recycle": 180, "pool_pre_ping": True})

engine = create_engine(_DB_URL, **_engine_kwargs)

# ── Session factory ────────────────────────────────────────────────────────────
# expire_on_commit=False: los objetos siguen accesibles tras el commit
# sin necesidad de re-consultar la BD.
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


@contextmanager
def get_db() -> Generator[Session, None, None]:
    """
    Context manager que provee una sesión SQLAlchemy con commit/rollback automático.

    - Commit automático al salir sin excepción.
    - Rollback automático si ocurre cualquier excepción.
    - Siempre cierra la sesión al finalizar.

    Uso:
        with get_db() as session:
            obj = session.get(User, user_id)
            session.add(new_obj)
    """
    session: Session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
