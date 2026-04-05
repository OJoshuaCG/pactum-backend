from fastapi import APIRouter, File, Query, UploadFile

from app.controllers.ai_import_controller import AIImportController
from app.schemas.ai_import import AIImportJobOut
from app.utils.file_upload import save_upload
from app.utils.pagination import PaginationDep
from app.utils.response import ApiResponse, paginated, success

router = APIRouter(prefix="/ai/import", tags=["AI Import"])

ALLOWED_TYPES = [
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
]


@router.get("/", response_model=ApiResponse[list[AIImportJobOut]])
async def list_jobs(
    tenant_id: int = Query(..., description="ID del tenant"),
    pagination: PaginationDep = None,
):
    """Lista los jobs de importación con IA del tenant."""
    ctrl = AIImportController()
    items = ctrl.list_jobs(tenant_id, limit=pagination.size, offset=pagination.offset)
    total = ctrl.count(tenant_id)
    return paginated(items, total=total, pagination=pagination)


@router.get("/{job_id}", response_model=ApiResponse[AIImportJobOut])
async def get_job(job_id: int):
    """Obtiene el estado y resultado de un job de importación."""
    return success(data=AIImportController().get_job(job_id))


@router.post("/", response_model=ApiResponse[AIImportJobOut], status_code=201)
async def create_import_job(
    tenant_id: int = Query(...),
    requested_by: int = Query(..., description="ID del usuario que inicia el import"),
    file: UploadFile = File(...),
):
    """
    Sube un documento (PDF, DOCX, TXT) para análisis con IA.
    El sistema extrae pasos, campos y genera una sugerencia de contrato.
    El job queda en estado 'pending' hasta que el worker lo procese.
    """
    file_info = await save_upload(file, allowed_types=ALLOWED_TYPES, max_size_mb=20)
    job = AIImportController().create_job(
        tenant_id=tenant_id,
        requested_by=requested_by,
        file_path=file_info["path"],
        file_name=file_info["original_name"],
        mime_type=file_info["content_type"],
    )
    return success(data=job, message="Job de importación creado. El análisis comenzará en breve.")
