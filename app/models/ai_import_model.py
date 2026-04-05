from datetime import datetime

from sqlalchemy import func, select

from app.core.session import get_db
from app.models.ai_import_job import AIImportJob


class AIImportModel:
    def find_all(self, tenant_id: int, limit: int = 50, offset: int = 0) -> list[AIImportJob]:
        with get_db() as session:
            return list(
                session.scalars(
                    select(AIImportJob)
                    .where(AIImportJob.tenant_id == tenant_id)
                    .order_by(AIImportJob.created_at.desc())
                    .limit(limit)
                    .offset(offset)
                ).all()
            )

    def find_by_id(self, job_id: int) -> AIImportJob | None:
        with get_db() as session:
            return session.get(AIImportJob, job_id)

    def create(self, data: dict) -> AIImportJob:
        with get_db() as session:
            job = AIImportJob(**data)
            session.add(job)
            session.flush()
            return job

    def update_status(self, job_id: int, status: str, **kwargs) -> AIImportJob | None:
        with get_db() as session:
            job = session.get(AIImportJob, job_id)
            if not job:
                return None
            job.status = status
            now = datetime.now().isoformat()
            if status == "processing":
                job.started_at = now
            if status in ("completed", "failed"):
                job.completed_at = now
            if "ai_suggestion" in kwargs:
                job.ai_suggestion = kwargs["ai_suggestion"]
            if "error_message" in kwargs:
                job.error_message = kwargs["error_message"]
            if "result_contract_id" in kwargs:
                job.result_contract_id = kwargs["result_contract_id"]
            session.flush()
            return job

    def count(self, tenant_id: int) -> int:
        with get_db() as session:
            return session.scalar(
                select(func.count()).select_from(AIImportJob).where(AIImportJob.tenant_id == tenant_id)
            ) or 0
