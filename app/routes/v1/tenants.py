from fastapi import APIRouter, Query

from app.controllers.tenant_controller import TenantController
from app.schemas.tenant import (
    SubscribeIn,
    SubscriptionOut,
    TenantCreate,
    TenantOut,
    TenantUpdate,
    TenantUsageOut,
)
from app.utils.pagination import PaginationDep
from app.utils.response import ApiResponse, empty, paginated, success

router = APIRouter(prefix="/tenants", tags=["Tenants"])


@router.get("/", response_model=ApiResponse[list[TenantOut]])
async def list_tenants(
    status: str | None = Query(None, pattern=r"^(active|suspended|cancelled)$"),
):
    """Lista todos los tenants con filtro opcional por estado."""
    return success(data=TenantController().list_tenants(status=status))


@router.get("/{tenant_id}", response_model=ApiResponse[TenantOut])
async def get_tenant(tenant_id: int):
    """Obtiene el detalle de un tenant."""
    return success(data=TenantController().get_tenant(tenant_id))


@router.post("/", response_model=ApiResponse[TenantOut], status_code=201)
async def create_tenant(body: TenantCreate):
    """Crea un nuevo tenant (empresa)."""
    return success(
        data=TenantController().create_tenant(body.model_dump()),
        message="Tenant creado exitosamente",
    )


@router.put("/{tenant_id}", response_model=ApiResponse[TenantOut])
async def update_tenant(tenant_id: int, body: TenantUpdate):
    """Actualiza datos del tenant."""
    data = body.model_dump(exclude_none=True)
    return success(data=TenantController().update_tenant(tenant_id, data))


@router.delete("/{tenant_id}", response_model=ApiResponse[None])
async def delete_tenant(tenant_id: int):
    """Elimina un tenant y todos sus datos (irreversible)."""
    TenantController().delete_tenant(tenant_id)
    return empty("Tenant eliminado exitosamente")


@router.get("/{tenant_id}/subscription", response_model=ApiResponse[SubscriptionOut])
async def get_subscription(tenant_id: int):
    """Obtiene la suscripción activa del tenant."""
    return success(data=TenantController().get_subscription(tenant_id))


@router.post("/{tenant_id}/subscribe", response_model=ApiResponse[SubscriptionOut], status_code=201)
async def subscribe(tenant_id: int, body: SubscribeIn):
    """Suscribe al tenant a un plan (cancela la suscripción activa previa)."""
    return success(
        data=TenantController().subscribe(tenant_id, body.plan_id, body.billing_cycle),
        message="Suscripción actualizada exitosamente",
    )


@router.get("/{tenant_id}/usage", response_model=ApiResponse[TenantUsageOut])
async def get_usage(tenant_id: int):
    """Obtiene estadísticas de uso del tenant para validar límites del plan."""
    return success(data=TenantController().get_usage(tenant_id))
