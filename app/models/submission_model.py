import secrets
from datetime import datetime

from sqlalchemy import func, select, text
from sqlalchemy.dialects.mysql import insert as mysql_insert

from app.core.session import get_db
from app.models.submission import (
    ContractSubmission,
    GeneratedDocument,
    SubmissionFieldValue,
    SubmissionFile,
    SubmissionSignature,
)


class SubmissionModel:
    # ── Submissions ───────────────────────────────────────────────────────────

    def find_all(
        self,
        tenant_id: int,
        status: str | None = None,
        contract_id: int | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[ContractSubmission]:
        with get_db() as session:
            q = (
                select(ContractSubmission)
                .where(ContractSubmission.tenant_id == tenant_id)
                .order_by(ContractSubmission.created_at.desc())
                .limit(limit)
                .offset(offset)
            )
            if status:
                q = q.where(ContractSubmission.status == status)
            if contract_id:
                q = q.where(ContractSubmission.contract_id == contract_id)
            return list(session.scalars(q).all())

    def find_by_id(self, submission_id: int) -> ContractSubmission | None:
        with get_db() as session:
            return session.get(ContractSubmission, submission_id)

    def find_by_token(self, token: str) -> ContractSubmission | None:
        with get_db() as session:
            return session.scalar(
                select(ContractSubmission).where(ContractSubmission.access_token == token)
            )

    def find_summary(self, submission_id: int) -> dict | None:
        with get_db() as session:
            row = session.execute(
                text("SELECT * FROM v_submission_summary WHERE submission_id = :id"),
                {"id": submission_id},
            ).mappings().first()
            return dict(row) if row else None

    def create(self, data: dict) -> ContractSubmission:
        with get_db() as session:
            sub = ContractSubmission(
                access_token=secrets.token_hex(32),
                **data,
            )
            session.add(sub)
            session.flush()
            return sub

    def update(self, submission_id: int, data: dict) -> ContractSubmission | None:
        with get_db() as session:
            sub = session.get(ContractSubmission, submission_id)
            if not sub:
                return None
            for key, value in data.items():
                # Convertir la cadena "CURRENT_TIMESTAMP" a datetime de Python
                if value == "CURRENT_TIMESTAMP":
                    value = datetime.now()
                setattr(sub, key, value)
            session.flush()
            return sub

    def count(self, tenant_id: int, status: str | None = None) -> int:
        with get_db() as session:
            q = (
                select(func.count())
                .select_from(ContractSubmission)
                .where(ContractSubmission.tenant_id == tenant_id)
            )
            if status:
                q = q.where(ContractSubmission.status == status)
            return session.scalar(q) or 0

    # ── Field values ──────────────────────────────────────────────────────────

    def upsert_field_value(self, submission_id: int, field_id: int, value: str | None) -> None:
        with get_db() as session:
            existing = session.scalar(
                select(SubmissionFieldValue).where(
                    SubmissionFieldValue.submission_id == submission_id,
                    SubmissionFieldValue.field_id == field_id,
                )
            )
            if existing:
                existing.value = value
            else:
                session.add(
                    SubmissionFieldValue(
                        submission_id=submission_id,
                        field_id=field_id,
                        value=value,
                    )
                )

    def find_field_values(self, submission_id: int) -> list[SubmissionFieldValue]:
        with get_db() as session:
            return list(
                session.scalars(
                    select(SubmissionFieldValue).where(
                        SubmissionFieldValue.submission_id == submission_id
                    )
                ).all()
            )

    # ── Files ─────────────────────────────────────────────────────────────────

    def find_files(self, submission_id: int) -> list[SubmissionFile]:
        with get_db() as session:
            return list(
                session.scalars(
                    select(SubmissionFile).where(SubmissionFile.submission_id == submission_id)
                ).all()
            )

    def create_file(self, data: dict) -> SubmissionFile:
        with get_db() as session:
            file = SubmissionFile(**data)
            session.add(file)
            session.flush()
            return file

    # ── Signatures ────────────────────────────────────────────────────────────

    def find_signatures(self, submission_id: int) -> list[SubmissionSignature]:
        with get_db() as session:
            return list(
                session.scalars(
                    select(SubmissionSignature).where(
                        SubmissionSignature.submission_id == submission_id
                    )
                ).all()
            )

    def upsert_signature(
        self, submission_id: int, field_id: int, image_path: str, ip: str | None
    ) -> None:
        with get_db() as session:
            existing = session.scalar(
                select(SubmissionSignature).where(
                    SubmissionSignature.submission_id == submission_id,
                    SubmissionSignature.field_id == field_id,
                )
            )
            if existing:
                existing.image_path = image_path
                existing.ip_address = ip
                existing.signed_at = datetime.now().isoformat()
            else:
                session.add(
                    SubmissionSignature(
                        submission_id=submission_id,
                        field_id=field_id,
                        image_path=image_path,
                        ip_address=ip,
                    )
                )

    # ── Generated documents ───────────────────────────────────────────────────

    def find_documents(self, submission_id: int) -> list[GeneratedDocument]:
        with get_db() as session:
            return list(
                session.scalars(
                    select(GeneratedDocument)
                    .where(GeneratedDocument.submission_id == submission_id)
                    .order_by(GeneratedDocument.generated_at.desc())
                ).all()
            )

    def find_document_by_id(self, document_id: int) -> GeneratedDocument | None:
        with get_db() as session:
            return session.get(GeneratedDocument, document_id)

    def create_document(self, data: dict) -> GeneratedDocument:
        with get_db() as session:
            doc = GeneratedDocument(**data)
            session.add(doc)
            session.flush()
            return doc
