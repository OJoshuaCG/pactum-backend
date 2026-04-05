from sqlalchemy import func, select

from app.core.session import get_db
from app.models.user import User


class UserModel:
    def find_by_id(self, user_id: int) -> User | None:
        with get_db() as session:
            return session.get(User, user_id)

    def find_by_email(self, tenant_id: int, email: str) -> User | None:
        with get_db() as session:
            return session.scalar(
                select(User).where(User.tenant_id == tenant_id, User.email == email)
            )

    def find_all(self, tenant_id: int, is_active: bool | None = None) -> list[User]:
        with get_db() as session:
            q = (
                select(User)
                .where(User.tenant_id == tenant_id)
                .order_by(User.created_at.desc())
            )
            if is_active is not None:
                q = q.where(User.is_active == is_active)
            return list(session.scalars(q).all())

    def create(self, data: dict) -> User:
        with get_db() as session:
            user = User(**data)
            session.add(user)
            session.flush()
            return user

    def update(self, user_id: int, data: dict) -> User | None:
        with get_db() as session:
            user = session.get(User, user_id)
            if not user:
                return None
            for key, value in data.items():
                setattr(user, key, value)
            session.flush()
            return user

    def delete(self, user_id: int) -> None:
        with get_db() as session:
            user = session.get(User, user_id)
            if user:
                session.delete(user)

    def count(self, tenant_id: int, is_active: bool | None = None) -> int:
        with get_db() as session:
            q = (
                select(func.count())
                .select_from(User)
                .where(User.tenant_id == tenant_id)
            )
            if is_active is not None:
                q = q.where(User.is_active == is_active)
            return session.scalar(q) or 0
