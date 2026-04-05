from sqlalchemy import func, select

from app.core.session import get_db
from app.models.client import Client


class ClientModel:
    def find_all(self, tenant_id: int, limit: int = 50, offset: int = 0) -> list[Client]:
        with get_db() as session:
            return list(
                session.scalars(
                    select(Client)
                    .where(Client.tenant_id == tenant_id)
                    .order_by(Client.created_at.desc())
                    .limit(limit)
                    .offset(offset)
                ).all()
            )

    def find_by_id(self, client_id: int) -> Client | None:
        with get_db() as session:
            return session.get(Client, client_id)

    def find_by_email(self, tenant_id: int, email: str) -> Client | None:
        with get_db() as session:
            return session.scalar(
                select(Client).where(
                    Client.tenant_id == tenant_id,
                    Client.email == email,
                )
            )

    def create(self, data: dict) -> Client:
        # El campo en el ORM es metadata_ (evita conflicto con Python builtin)
        if "metadata" in data:
            data["metadata_"] = data.pop("metadata")
        with get_db() as session:
            client = Client(**data)
            session.add(client)
            session.flush()
            return client

    def update(self, client_id: int, data: dict) -> Client | None:
        if "metadata" in data:
            data["metadata_"] = data.pop("metadata")
        with get_db() as session:
            client = session.get(Client, client_id)
            if not client:
                return None
            for key, value in data.items():
                setattr(client, key, value)
            session.flush()
            return client

    def delete(self, client_id: int) -> None:
        with get_db() as session:
            client = session.get(Client, client_id)
            if client:
                session.delete(client)

    def count(self, tenant_id: int) -> int:
        with get_db() as session:
            return session.scalar(
                select(func.count()).select_from(Client).where(Client.tenant_id == tenant_id)
            ) or 0
