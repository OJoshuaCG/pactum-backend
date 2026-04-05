from app.exceptions import AppHttpException
from app.models.client import Client
from app.models.client_model import ClientModel


class ClientController:
    def __init__(self):
        self.model = ClientModel()

    def list_clients(self, tenant_id: int, limit: int = 50, offset: int = 0) -> list[Client]:
        return self.model.find_all(tenant_id, limit=limit, offset=offset)

    def get_client(self, client_id: int) -> Client:
        client = self.model.find_by_id(client_id)
        if not client:
            raise AppHttpException("Cliente no encontrado", 404, {"client_id": client_id})
        return client

    def create_client(self, data: dict) -> Client:
        existing = self.model.find_by_email(data["tenant_id"], data["email"])
        if existing:
            raise AppHttpException(
                "Ya existe un cliente con ese email en este tenant", 409, {"email": data["email"]}
            )
        return self.model.create(data)

    def update_client(self, client_id: int, data: dict) -> Client:
        client = self.get_client(client_id)
        if "email" in data:
            existing = self.model.find_by_email(client.tenant_id, data["email"])
            if existing and existing.id != client_id:
                raise AppHttpException("El email ya está en uso", 409, {"email": data["email"]})
        return self.model.update(client_id, data)

    def delete_client(self, client_id: int) -> None:
        self.get_client(client_id)
        self.model.delete(client_id)

    def count(self, tenant_id: int) -> int:
        return self.model.count(tenant_id)
