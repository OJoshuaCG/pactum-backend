from app.exceptions import AppHttpException
from app.models.tenant import Tenant, TenantSubscription
from app.models.tenant_model import TenantModel
from app.models.plan_model import PlanModel


class TenantController:
    def __init__(self):
        self.model = TenantModel()
        self.plan_model = PlanModel()

    def list_tenants(self, status: str | None = None) -> list[Tenant]:
        return self.model.find_all(status=status)

    def get_tenant(self, tenant_id: int) -> Tenant:
        tenant = self.model.find_by_id(tenant_id)
        if not tenant:
            raise AppHttpException("Tenant no encontrado", 404, {"tenant_id": tenant_id})
        return tenant

    def create_tenant(self, data: dict) -> Tenant:
        if self.model.find_by_slug(data["slug"]):
            raise AppHttpException("El slug ya está en uso", 409, {"slug": data["slug"]})
        if self.model.find_by_email(data["email"]):
            raise AppHttpException("El email ya está registrado", 409, {"email": data["email"]})
        return self.model.create(data)

    def update_tenant(self, tenant_id: int, data: dict) -> Tenant:
        tenant = self.get_tenant(tenant_id)
        if "email" in data:
            existing = self.model.find_by_email(data["email"])
            if existing and existing.id != tenant_id:
                raise AppHttpException("El email ya está en uso", 409, {"email": data["email"]})
        return self.model.update(tenant_id, data)

    def delete_tenant(self, tenant_id: int) -> None:
        self.get_tenant(tenant_id)
        self.model.delete(tenant_id)

    def get_subscription(self, tenant_id: int) -> TenantSubscription:
        self.get_tenant(tenant_id)
        sub = self.model.find_active_subscription(tenant_id)
        if not sub:
            raise AppHttpException("El tenant no tiene suscripción activa", 404, {"tenant_id": tenant_id})
        return sub

    def subscribe(self, tenant_id: int, plan_id: int, billing_cycle: str) -> TenantSubscription:
        self.get_tenant(tenant_id)
        plan = self.plan_model.find_by_id(plan_id)
        if not plan:
            raise AppHttpException("Plan no encontrado", 404, {"plan_id": plan_id})
        if not plan.is_active:
            raise AppHttpException("El plan no está disponible", 422, {"plan_id": plan_id})
        return self.model.create_subscription({
            "tenant_id": tenant_id,
            "plan_id": plan_id,
            "billing_cycle": billing_cycle,
        })

    def get_usage(self, tenant_id: int) -> dict:
        self.get_tenant(tenant_id)
        usage = self.model.find_usage(tenant_id)
        if not usage:
            raise AppHttpException("No se encontró información de uso", 404, {"tenant_id": tenant_id})
        return usage
