from fastapi import APIRouter

from app.controllers.plan_controller import PlanController
from app.schemas.plan import PlanCreate, PlanOut, PlanUpdate
from app.utils.response import ApiResponse, empty, success

router = APIRouter(prefix="/plans", tags=["Plans"])


@router.get("/", response_model=ApiResponse[list[PlanOut]])
async def list_plans():
    """Lista todos los planes de suscripción activos."""
    return success(data=PlanController().list_plans(only_active=True))


@router.get("/all", response_model=ApiResponse[list[PlanOut]])
async def list_all_plans():
    """Lista todos los planes incluyendo inactivos (administración)."""
    return success(data=PlanController().list_plans(only_active=False))


@router.get("/{plan_id}", response_model=ApiResponse[PlanOut])
async def get_plan(plan_id: int):
    """Obtiene el detalle de un plan."""
    return success(data=PlanController().get_plan(plan_id))


@router.post("/", response_model=ApiResponse[PlanOut], status_code=201)
async def create_plan(body: PlanCreate):
    """Crea un nuevo plan de suscripción."""
    return success(data=PlanController().create_plan(body.model_dump()), message="Plan creado exitosamente")


@router.put("/{plan_id}", response_model=ApiResponse[PlanOut])
async def update_plan(plan_id: int, body: PlanUpdate):
    """Actualiza un plan de suscripción."""
    data = body.model_dump(exclude_none=True)
    return success(data=PlanController().update_plan(plan_id, data))
