from sqlalchemy import JSON, Boolean, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class SubscriptionPlan(Base, TimestampMixin):
    __tablename__ = "subscription_plans"

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    price_monthly: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, server_default="0.00")
    price_yearly: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, server_default="0.00")
    max_users: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="1")
    max_contracts: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="3")
    max_submissions: Mapped[int] = mapped_column(nullable=False, server_default="50")
    max_storage_mb: Mapped[int] = mapped_column(nullable=False, server_default="100")
    features: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="1")

    def __repr__(self) -> str:
        return f"<SubscriptionPlan(id={self.id}, name='{self.name}')>"
