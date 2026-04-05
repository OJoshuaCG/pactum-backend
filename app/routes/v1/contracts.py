from fastapi import APIRouter, Query

from app.controllers.contract_controller import ContractController
from app.schemas.contract import (
    ContractCreate,
    ContractOut,
    ContractStatusUpdate,
    ContractUpdate,
    FieldCreate,
    FieldOptionCreate,
    FieldOptionOut,
    FieldOptionUpdate,
    FieldOut,
    FieldUpdate,
    StepCreate,
    StepOut,
    StepUpdate,
    StepsReorder,
    TemplateCreate,
    TemplateOut,
)
from app.utils.pagination import PaginationDep
from app.utils.response import ApiResponse, empty, paginated, success

router = APIRouter(prefix="/contracts", tags=["Contracts"])


# =============================================================================
# CONTRACTS
# =============================================================================

@router.get("/", response_model=ApiResponse[list[ContractOut]])
async def list_contracts(
    tenant_id: int = Query(..., description="ID del tenant"),
    status: str | None = Query(None, pattern=r"^(draft|active|archived)$"),
    pagination: PaginationDep = None,
):
    """Lista los contratos del tenant con filtro opcional por estado."""
    ctrl = ContractController()
    items = ctrl.list_contracts(tenant_id, status=status, limit=pagination.size, offset=pagination.offset)
    total = ctrl.count(tenant_id, status=status)
    return paginated(items, total=total, pagination=pagination)


@router.get("/{contract_id}", response_model=ApiResponse[ContractOut])
async def get_contract(contract_id: int):
    """Obtiene el detalle de un contrato."""
    return success(data=ContractController().get_contract(contract_id))


@router.post("/", response_model=ApiResponse[ContractOut], status_code=201)
async def create_contract(body: ContractCreate):
    """Crea un nuevo contrato en estado borrador."""
    return success(
        data=ContractController().create_contract(body.model_dump()),
        message="Contrato creado exitosamente",
    )


@router.put("/{contract_id}", response_model=ApiResponse[ContractOut])
async def update_contract(contract_id: int, body: ContractUpdate):
    """Actualiza nombre, descripción o settings del contrato."""
    data = body.model_dump(exclude_none=True)
    return success(data=ContractController().update_contract(contract_id, data))


@router.patch("/{contract_id}/status", response_model=ApiResponse[ContractOut])
async def update_status(contract_id: int, body: ContractStatusUpdate):
    """Cambia el estado del contrato: draft → active → archived."""
    return success(data=ContractController().update_status(contract_id, body.status))


@router.delete("/{contract_id}", response_model=ApiResponse[None])
async def delete_contract(contract_id: int):
    """Elimina un contrato en estado borrador o archivado."""
    ContractController().delete_contract(contract_id)
    return empty("Contrato eliminado exitosamente")


# =============================================================================
# STEPS
# =============================================================================

@router.get("/{contract_id}/steps", response_model=ApiResponse[list[StepOut]])
async def list_steps(contract_id: int):
    """Lista los pasos del wizard de un contrato ordenados por sort_order."""
    return success(data=ContractController().list_steps(contract_id))


@router.post("/{contract_id}/steps", response_model=ApiResponse[StepOut], status_code=201)
async def create_step(contract_id: int, body: StepCreate):
    """Agrega un nuevo paso al wizard del contrato."""
    return success(
        data=ContractController().create_step(contract_id, body.model_dump()),
        message="Paso creado exitosamente",
    )


@router.put("/{contract_id}/steps/reorder", response_model=ApiResponse[list[StepOut]])
async def reorder_steps(contract_id: int, body: StepsReorder):
    """Reordena los pasos del wizard. Envía lista de {step_id, sort_order}."""
    return success(data=ContractController().reorder_steps(contract_id, body.steps))


@router.put("/{contract_id}/steps/{step_id}", response_model=ApiResponse[StepOut])
async def update_step(contract_id: int, step_id: int, body: StepUpdate):
    """Actualiza un paso del wizard."""
    data = body.model_dump(exclude_none=True)
    return success(data=ContractController().update_step(step_id, data))


@router.delete("/{contract_id}/steps/{step_id}", response_model=ApiResponse[None])
async def delete_step(contract_id: int, step_id: int):
    """Elimina un paso y todos sus campos."""
    ContractController().delete_step(step_id)
    return empty("Paso eliminado exitosamente")


# =============================================================================
# FIELDS
# =============================================================================

@router.get("/{contract_id}/steps/{step_id}/fields", response_model=ApiResponse[list[FieldOut]])
async def list_fields(contract_id: int, step_id: int):
    """Lista los campos de un paso con sus opciones."""
    return success(data=ContractController().list_fields(step_id))


@router.post("/{contract_id}/steps/{step_id}/fields", response_model=ApiResponse[FieldOut], status_code=201)
async def create_field(contract_id: int, step_id: int, body: FieldCreate):
    """Agrega un campo al paso. variable_name debe ser único en el contrato."""
    return success(
        data=ContractController().create_field(step_id, body.model_dump()),
        message="Campo creado exitosamente",
    )


@router.put("/{contract_id}/steps/{step_id}/fields/{field_id}", response_model=ApiResponse[FieldOut])
async def update_field(contract_id: int, step_id: int, field_id: int, body: FieldUpdate):
    """Actualiza un campo del formulario."""
    data = body.model_dump(exclude_none=True)
    return success(data=ContractController().update_field(field_id, data))


@router.delete("/{contract_id}/steps/{step_id}/fields/{field_id}", response_model=ApiResponse[None])
async def delete_field(contract_id: int, step_id: int, field_id: int):
    """Elimina un campo y sus opciones."""
    ContractController().delete_field(field_id)
    return empty("Campo eliminado exitosamente")


# =============================================================================
# FIELD OPTIONS
# =============================================================================

@router.get(
    "/{contract_id}/steps/{step_id}/fields/{field_id}/options",
    response_model=ApiResponse[list[FieldOptionOut]],
)
async def list_options(contract_id: int, step_id: int, field_id: int):
    """Lista las opciones de un campo select/radio/checkbox."""
    return success(data=ContractController().list_options(field_id))


@router.post(
    "/{contract_id}/steps/{step_id}/fields/{field_id}/options",
    response_model=ApiResponse[FieldOptionOut],
    status_code=201,
)
async def create_option(contract_id: int, step_id: int, field_id: int, body: FieldOptionCreate):
    """Agrega una opción a un campo select/radio/checkbox."""
    return success(
        data=ContractController().create_option(field_id, body.model_dump()),
        message="Opción creada exitosamente",
    )


@router.put(
    "/{contract_id}/steps/{step_id}/fields/{field_id}/options/{option_id}",
    response_model=ApiResponse[FieldOptionOut],
)
async def update_option(contract_id: int, step_id: int, field_id: int, option_id: int, body: FieldOptionUpdate):
    """Actualiza una opción."""
    data = body.model_dump(exclude_none=True)
    return success(data=ContractController().update_option(option_id, data))


@router.delete(
    "/{contract_id}/steps/{step_id}/fields/{field_id}/options/{option_id}",
    response_model=ApiResponse[None],
)
async def delete_option(contract_id: int, step_id: int, field_id: int, option_id: int):
    """Elimina una opción."""
    ContractController().delete_option(option_id)
    return empty("Opción eliminada exitosamente")


# =============================================================================
# TEMPLATES
# =============================================================================

@router.get("/{contract_id}/templates", response_model=ApiResponse[list[TemplateOut]])
async def list_templates(contract_id: int):
    """Lista el historial de versiones del template del contrato."""
    return success(data=ContractController().list_templates(contract_id))


@router.get("/{contract_id}/templates/current", response_model=ApiResponse[TemplateOut])
async def get_current_template(contract_id: int):
    """Obtiene el template activo (versión actual) del contrato."""
    return success(data=ContractController().get_current_template(contract_id))


@router.post("/{contract_id}/templates", response_model=ApiResponse[TemplateOut], status_code=201)
async def create_template(contract_id: int, body: TemplateCreate):
    """Crea una nueva versión del template. Desactiva la versión anterior."""
    return success(
        data=ContractController().create_template(contract_id, body.created_by, body.content),
        message="Template actualizado exitosamente",
    )
