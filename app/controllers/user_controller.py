from app.exceptions import AppHttpException
from app.models.user import User
from app.models.user_model import UserModel


class UserController:
    def __init__(self):
        self.user_model = UserModel()

    def get_user(self, user_id: int) -> User:
        user = self.user_model.find_by_id(user_id)
        if not user:
            raise AppHttpException("Usuario no encontrado", 404, {"user_id": user_id})
        return user

    def list_users(self, tenant_id: int, is_active: bool | None = None) -> list[User]:
        return self.user_model.find_all(tenant_id, is_active=is_active)

    def create_user(self, data: dict) -> User:
        existing = self.user_model.find_by_email(data["tenant_id"], data["email"])
        if existing:
            raise AppHttpException("El email ya está en uso", 409, {"email": data["email"]})
        return self.user_model.create(data)

    def update_user(self, user_id: int, data: dict) -> User:
        user = self.get_user(user_id)
        if "email" in data:
            existing = self.user_model.find_by_email(user.tenant_id, data["email"])
            if existing and existing.id != user_id:
                raise AppHttpException("El email ya está en uso", 409, {"email": data["email"]})
        updated = self.user_model.update(user_id, data)
        return updated

    def deactivate_user(self, user_id: int) -> None:
        self.get_user(user_id)
        self.user_model.update(user_id, {"is_active": False})

    def delete_user(self, user_id: int) -> None:
        self.get_user(user_id)
        self.user_model.delete(user_id)
