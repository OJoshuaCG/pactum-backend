from sqlalchemy import func, select, text, update

from app.core.session import get_db
from app.models.tenant import Tenant, TenantSubscription
from app.models.subscription_plan import SubscriptionPlan


class TenantModel:
    # ── Tenants ───────────────────────────────────────────────────────────────

    def find_all(self, status: str | None = None) -> list[Tenant]:
        with get_db() as session:
            q = select(Tenant).order_by(Tenant.created_at.desc())
            if status:
                q = q.where(Tenant.status == status)
            return list(session.scalars(q).all())

    def find_by_id(self, tenant_id: int) -> Tenant | None:
        with get_db() as session:
            return session.get(Tenant, tenant_id)

    def find_by_slug(self, slug: str) -> Tenant | None:
        with get_db() as session:
            return session.scalar(select(Tenant).where(Tenant.slug == slug))

    def find_by_email(self, email: str) -> Tenant | None:
        with get_db() as session:
            return session.scalar(select(Tenant).where(Tenant.email == email))

    def create(self, data: dict) -> Tenant:
        with get_db() as session:
            tenant = Tenant(**data)
            session.add(tenant)
            session.flush()
            return tenant

    def update(self, tenant_id: int, data: dict) -> Tenant | None:
        with get_db() as session:
            tenant = session.get(Tenant, tenant_id)
            if not tenant:
                return None
            for key, value in data.items():
                setattr(tenant, key, value)
            session.flush()
            return tenant

    def delete(self, tenant_id: int) -> None:
        with get_db() as session:
            tenant = session.get(Tenant, tenant_id)
            if tenant:
                session.delete(tenant)

    def count(self) -> int:
        with get_db() as session:
            return session.scalar(select(func.count()).select_from(Tenant)) or 0

    # ── Subscriptions ─────────────────────────────────────────────────────────

    def find_active_subscription(self, tenant_id: int) -> TenantSubscription | None:
        with get_db() as session:
            return session.scalar(
                select(TenantSubscription)
                .where(
                    TenantSubscription.tenant_id == tenant_id,
                    TenantSubscription.status == "active",
                )
                .order_by(TenantSubscription.created_at.desc())
                .limit(1)
            )

    def find_subscription_by_id(self, sub_id: int) -> TenantSubscription | None:
        with get_db() as session:
            return session.get(TenantSubscription, sub_id)

    def create_subscription(self, data: dict) -> TenantSubscription:
        with get_db() as session:
            # Cancelar suscripción activa previa en la misma transacción
            session.execute(
                update(TenantSubscription)
                .where(
                    TenantSubscription.tenant_id == data["tenant_id"],
                    TenantSubscription.status == "active",
                )
                .values(status="cancelled")
            )
            sub = TenantSubscription(**data, status="active")
            session.add(sub)
            session.flush()
            return sub

    # ── Usage (SQL view) ──────────────────────────────────────────────────────

    def find_usage(self, tenant_id: int) -> dict | None:
        with get_db() as session:
            row = session.execute(
                text("SELECT * FROM v_tenant_usage WHERE tenant_id = :id"),
                {"id": tenant_id},
            ).mappings().first()
            return dict(row) if row else None
