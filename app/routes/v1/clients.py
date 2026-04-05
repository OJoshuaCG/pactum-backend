from fastapi import APIRouter, Query

from app.controllers.client_controller import ClientController
from app.schemas.client import ClientCreate, ClientOut, ClientUpdate
from app.utils.pagination import PaginationDep
from app.utils.response import ApiResponse, empty, paginated, success

router = APIRouter(prefix="/clients", tags=["Clients"])


@router.get("/", response_model=ApiResponse[list[ClientOut]])
async def list_clients(
    tenant_id: int = Query(..., description="ID del tenant"),
    pagination: PaginationDep = None,
):
    """Lista los clientes del tenant con paginación."""
    ctrl = ClientController()
    items = ctrl.list_clients(tenant_id, limit=pagination.size, offset=pagination.offset)
    total = ctrl.count(tenant_id)
    return paginated(items, total=total, pagination=pagination)


@router.get("/{client_id}", response_model=ApiResponse[ClientOut])
async def get_client(client_id: int):
    """Obtiene el detalle de un cliente."""
    return success(data=ClientController().get_client(client_id))


@router.post("/", response_model=ApiResponse[ClientOut], status_code=201)
async def create_client(body: ClientCreate):
    """Registra un nuevo cliente para un tenant."""
    return success(
        data=ClientController().create_client(body.model_dump()),
        message="Cliente creado exitosamente",
    )


@router.put("/{client_id}", response_model=ApiResponse[ClientOut])
async def update_client(client_id: int, body: ClientUpdate):
    """Actualiza datos de un cliente."""
    data = body.model_dump(exclude_none=True)
    return success(data=ClientController().update_client(client_id, data))


@router.delete("/{client_id}", response_model=ApiResponse[None])
async def delete_client(client_id: int):
    """Elimina un cliente."""
    ClientController().delete_client(client_id)
    return empty("Cliente eliminado exitosamente")
