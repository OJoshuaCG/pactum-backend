from pathlib import Path

from fastapi import APIRouter, File, Query, Request, UploadFile

from app.controllers.submission_controller import SubmissionController
from app.core.context import current_request_ip
from app.schemas.submission import (
    GenerateDocumentIn,
    GeneratedDocumentOut,
    PublicSubmissionOut,
    StepSubmitIn,
    SubmissionCreate,
    SubmissionFileOut,
    SubmissionOut,
    SubmissionSignatureOut,
    SubmissionSummaryOut,
)
from app.utils.file_upload import save_upload
from app.utils.pagination import PaginationDep
from app.utils.response import ApiResponse, empty, paginated, success

router = APIRouter(prefix="/submissions", tags=["Submissions"])
public_router = APIRouter(prefix="/public/submissions", tags=["Public — Submissions"])


# =============================================================================
# SUBMISSIONS (tenant — requiere auth en producción)
# =============================================================================

@router.get("/", response_model=ApiResponse[list[SubmissionOut]])
async def list_submissions(
    tenant_id: int = Query(..., description="ID del tenant"),
    status: str | None = Query(None, pattern=r"^(pending|in_progress|completed|expired|cancelled)$"),
    contract_id: int | None = Query(None),
    pagination: PaginationDep = None,
):
    """Lista las submissions del tenant con filtros opcionales."""
    ctrl = SubmissionController()
    items = ctrl.list_submissions(
        tenant_id, status=status, contract_id=contract_id,
        limit=pagination.size, offset=pagination.offset
    )
    total = ctrl.count(tenant_id, status=status)
    return paginated(items, total=total, pagination=pagination)


@router.get("/{submission_id}", response_model=ApiResponse[SubmissionSummaryOut])
async def get_submission(submission_id: int):
    """Obtiene el resumen completo de una submission (incluye info de cliente y documento)."""
    return success(data=SubmissionController().get_submission_summary(submission_id))


@router.post("/", response_model=ApiResponse[SubmissionOut], status_code=201)
async def create_submission(body: SubmissionCreate):
    """Crea una nueva submission y genera el access_token para compartir con el cliente."""
    return success(
        data=SubmissionController().create_submission(body.model_dump()),
        message="Submission creada. Comparte el access_token con el cliente.",
    )


@router.patch("/{submission_id}/status", response_model=ApiResponse[SubmissionOut])
async def update_status(
    submission_id: int,
    status: str = Query(..., pattern=r"^(cancelled|expired)$"),
):
    """Cancela o marca como expirada una submission."""
    return success(data=SubmissionController().update_status(submission_id, status))


@router.get("/{submission_id}/files", response_model=ApiResponse[list[SubmissionFileOut]])
async def list_files(submission_id: int):
    """Lista los archivos subidos en una submission."""
    return success(data=SubmissionController().list_files(submission_id))


@router.post("/{submission_id}/files/{field_id}", response_model=ApiResponse[SubmissionFileOut], status_code=201)
async def upload_file(submission_id: int, field_id: int, file: UploadFile = File(...)):
    """Sube un archivo para un campo de tipo 'file'. El archivo se guarda en uploads/."""
    file_info = await save_upload(file, max_size_mb=20)
    file_path = Path(file_info["path"])
    saved = SubmissionController().save_file(submission_id, field_id, {
        "original_name": file_info["original_name"],
        "stored_path": file_info["path"],
        "mime_type": file_info["content_type"],
        "size_bytes": file_info["size"],
    })
    return success(data=saved, message="Archivo subido exitosamente")


@router.get("/{submission_id}/documents", response_model=ApiResponse[list[GeneratedDocumentOut]])
async def list_documents(submission_id: int):
    """Lista los documentos generados de una submission."""
    return success(data=SubmissionController().list_documents(submission_id))


@router.post("/{submission_id}/documents/generate", response_model=ApiResponse[GeneratedDocumentOut], status_code=201)
async def generate_document(submission_id: int, body: GenerateDocumentIn):
    """
    Registra un documento generado externamente.
    La generación real del PDF/DOCX se implementa en el servicio de documentos.
    """
    sub = SubmissionController().get_submission(submission_id)
    # Placeholder: en producción aquí se llamaría al servicio de renderizado
    doc = SubmissionController().register_document(
        submission_id=submission_id,
        tenant_id=sub["tenant_id"],
        fmt=body.format,
        stored_path=f"documents/{submission_id}/{body.format}",
        size_bytes=0,
    )
    return success(data=doc, message="Documento registrado")


# =============================================================================
# PUBLIC (sin autenticación — acceso por token)
# =============================================================================

@public_router.get("/{token}", response_model=ApiResponse[PublicSubmissionOut])
async def get_public_submission(token: str):
    """
    Obtiene los datos de la submission por token público.
    Usado por el wizard de firma del cliente.
    """
    sub = SubmissionController().get_by_token(token)
    return success(data=sub)


@public_router.post("/{token}/steps/{step_index}", response_model=ApiResponse[SubmissionOut])
async def submit_step(token: str, step_index: int, body: StepSubmitIn, request: Request):
    """
    Guarda los valores del paso actual del wizard.
    Puede llamarse múltiples veces (idempotente por campo).
    """
    ip = current_request_ip.get(None)
    sub = SubmissionController().save_step_values(
        token, step_index, [v.model_dump() for v in body.values],
        body.client_email, body.client_name, ip
    )
    return success(data=sub, message=f"Paso {step_index} guardado")


@public_router.post("/{token}/complete", response_model=ApiResponse[SubmissionOut])
async def complete_submission(token: str):
    """
    Marca la submission como completada.
    Debe llamarse tras guardar todos los pasos del wizard.
    """
    sub = SubmissionController().complete_submission(token)
    return success(data=sub, message="Formulario completado exitosamente")


@public_router.post(
    "/{token}/files/{field_id}",
    response_model=ApiResponse[SubmissionFileOut],
    status_code=201,
)
async def upload_file_public(token: str, field_id: int, file: UploadFile = File(...)):
    """Sube un archivo en el contexto del wizard público."""
    sub = SubmissionController().get_by_token(token)
    file_info = await save_upload(file, max_size_mb=20)
    saved = SubmissionController().save_file(sub["id"], field_id, {
        "original_name": file_info["original_name"],
        "stored_path": file_info["path"],
        "mime_type": file_info["content_type"],
        "size_bytes": file_info["size"],
    })
    return success(data=saved, message="Archivo subido exitosamente")


@public_router.post(
    "/{token}/signatures/{field_id}",
    response_model=ApiResponse[list[SubmissionSignatureOut]],
    status_code=201,
)
async def save_signature(token: str, field_id: int, file: UploadFile = File(...), request: Request = None):
    """
    Guarda la firma digital (imagen PNG del canvas) para un campo de tipo 'signature'.
    Enviar el PNG como multipart/form-data.
    """
    sub = SubmissionController().get_by_token(token)
    file_info = await save_upload(file, allowed_types=["image/png", "image/jpeg"], max_size_mb=5)
    ip = current_request_ip.get(None)
    sigs = SubmissionController().save_signature(sub["id"], field_id, file_info["path"], ip)
    return success(data=sigs, message="Firma guardada exitosamente")
