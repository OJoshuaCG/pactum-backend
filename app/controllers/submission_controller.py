from datetime import datetime

from app.exceptions import AppHttpException
from app.models.contract_model import ContractModel
from app.models.submission import (
    ContractSubmission,
    GeneratedDocument,
    SubmissionFile,
    SubmissionSignature,
)
from app.models.submission_model import SubmissionModel


class SubmissionController:
    def __init__(self):
        self.model = SubmissionModel()
        self.contract_model = ContractModel()

    # ── Submissions (tenant side) ─────────────────────────────────────────────

    def list_submissions(
        self, tenant_id: int, status: str | None = None,
        contract_id: int | None = None, limit: int = 50, offset: int = 0,
    ) -> list[ContractSubmission]:
        return self.model.find_all(
            tenant_id, status=status, contract_id=contract_id,
            limit=limit, offset=offset,
        )

    def get_submission(self, submission_id: int) -> ContractSubmission:
        sub = self.model.find_by_id(submission_id)
        if not sub:
            raise AppHttpException("Submission no encontrada", 404, {"submission_id": submission_id})
        return sub

    def get_submission_summary(self, submission_id: int) -> dict:
        summary = self.model.find_summary(submission_id)
        if not summary:
            raise AppHttpException("Submission no encontrada", 404, {"submission_id": submission_id})
        return summary

    def create_submission(self, data: dict) -> ContractSubmission:
        contract = self.contract_model.find_by_id(data["contract_id"])
        if not contract:
            raise AppHttpException("Contrato no encontrado", 404, {"contract_id": data["contract_id"]})
        if contract.status != "active":
            raise AppHttpException(
                "Solo se pueden crear submissions de contratos activos", 422,
                {"status": contract.status},
            )
        template = self.contract_model.find_current_template(data["contract_id"])
        if not template:
            raise AppHttpException("El contrato no tiene template activo", 422)
        data["template_id"] = template.id
        return self.model.create(data)

    def update_status(self, submission_id: int, status: str) -> ContractSubmission:
        sub = self.get_submission(submission_id)
        if sub.status == "completed":
            raise AppHttpException("Una submission completada no puede modificarse", 422)
        return self.model.update(submission_id, {"status": status})

    def count(self, tenant_id: int, status: str | None = None) -> int:
        return self.model.count(tenant_id, status)

    # ── Public (no auth) ──────────────────────────────────────────────────────

    def get_by_token(self, token: str) -> ContractSubmission:
        sub = self.model.find_by_token(token)
        if not sub:
            raise AppHttpException("Enlace inválido o no encontrado", 404)
        if sub.status == "expired":
            raise AppHttpException("Este enlace ha expirado", 410)
        if sub.status == "cancelled":
            raise AppHttpException("Este enlace ha sido cancelado", 410)
        if sub.status == "completed":
            raise AppHttpException("Este formulario ya fue completado", 410)
        return sub

    def save_step_values(
        self, token: str, step_index: int, values: list[dict],
        client_email: str | None, client_name: str | None, ip: str | None,
    ) -> ContractSubmission:
        sub = self.get_by_token(token)
        updates: dict = {"current_step": step_index, "status": "in_progress"}
        if client_email:
            updates["client_email"] = client_email
        if client_name:
            updates["client_name"] = client_name
        if ip:
            updates["ip_address"] = ip
        self.model.update(sub.id, updates)
        for item in values:
            self.model.upsert_field_value(sub.id, item["field_id"], item["value"])
        return self.model.find_by_id(sub.id)

    def complete_submission(self, token: str) -> ContractSubmission:
        sub = self.get_by_token(token)
        return self.model.update(sub.id, {
            "status": "completed",
            "submitted_at": "CURRENT_TIMESTAMP",
        })

    # ── Files ─────────────────────────────────────────────────────────────────

    def list_files(self, submission_id: int) -> list[SubmissionFile]:
        self.get_submission(submission_id)
        return self.model.find_files(submission_id)

    def save_file(self, submission_id: int, field_id: int, file_info: dict) -> SubmissionFile:
        self.get_submission(submission_id)
        return self.model.create_file({
            "submission_id": submission_id,
            "field_id": field_id,
            **file_info,
        })

    # ── Signatures ────────────────────────────────────────────────────────────

    def save_signature(
        self, submission_id: int, field_id: int, image_path: str, ip: str | None
    ) -> list[SubmissionSignature]:
        self.get_submission(submission_id)
        self.model.upsert_signature(submission_id, field_id, image_path, ip)
        return self.model.find_signatures(submission_id)

    # ── Documents ─────────────────────────────────────────────────────────────

    def list_documents(self, submission_id: int) -> list[GeneratedDocument]:
        self.get_submission(submission_id)
        return self.model.find_documents(submission_id)

    def register_document(
        self, submission_id: int, tenant_id: int, fmt: str, stored_path: str, size_bytes: int
    ) -> GeneratedDocument:
        return self.model.create_document({
            "submission_id": submission_id,
            "tenant_id": tenant_id,
            "format": fmt,
            "stored_path": stored_path,
            "size_bytes": size_bytes,
        })

    def get_document(self, document_id: int) -> GeneratedDocument:
        doc = self.model.find_document_by_id(document_id)
        if not doc:
            raise AppHttpException("Documento no encontrado", 404, {"document_id": document_id})
        return doc
