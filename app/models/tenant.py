from sqlalchemy import JSON, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Tenant(Base, TimestampMixin):
    __tablename__ = "tenants"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    slug: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    logo_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    settings: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(
        Enum("active", "suspended", "cancelled"),
        nullable=False,
        server_default="active",
    )

    subscriptions: Mapped[list["TenantSubscription"]] = relationship(
        back_populates="tenant", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Tenant(id={self.id}, slug='{self.slug}')>"


class TenantSubscription(Base, TimestampMixin):
    __tablename__ = "tenant_subscriptions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    plan_id: Mapped[int] = mapped_column(ForeignKey("subscription_plans.id"), nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("active", "cancelled", "past_due", "trialing"),
        nullable=False,
        server_default="trialing",
    )
    billing_cycle: Mapped[str] = mapped_column(
        Enum("monthly", "yearly"),
        nullable=False,
        server_default="monthly",
    )
    started_at: Mapped[str | None] = mapped_column(nullable=True)
    expires_at: Mapped[str | None] = mapped_column(nullable=True)
    cancelled_at: Mapped[str | None] = mapped_column(nullable=True)

    tenant: Mapped["Tenant"] = relationship(back_populates="subscriptions")
    plan: Mapped["SubscriptionPlan"] = relationship()  # type: ignore[name-defined]

    def __repr__(self) -> str:
        return f"<TenantSubscription(id={self.id}, tenant_id={self.tenant_id}, status='{self.status}')>"
