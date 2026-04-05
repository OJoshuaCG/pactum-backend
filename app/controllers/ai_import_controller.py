from app.exceptions import AppHttpException
from app.models.ai_import_job import AIImportJob
from app.models.ai_import_model import AIImportModel


class AIImportController:
    def __init__(self):
        self.model = AIImportModel()

    def list_jobs(self, tenant_id: int, limit: int = 50, offset: int = 0) -> list[AIImportJob]:
        return self.model.find_all(tenant_id, limit=limit, offset=offset)

    def get_job(self, job_id: int) -> AIImportJob:
        job = self.model.find_by_id(job_id)
        if not job:
            raise AppHttpException("Job de importación no encontrado", 404, {"job_id": job_id})
        return job

    def create_job(
        self, tenant_id: int, requested_by: int,
        file_path: str, file_name: str, mime_type: str,
    ) -> AIImportJob:
        return self.model.create({
            "tenant_id": tenant_id,
            "requested_by": requested_by,
            "original_file_path": file_path,
            "original_file_name": file_name,
            "mime_type": mime_type,
        })

    def count(self, tenant_id: int) -> int:
        return self.model.count(tenant_id)
