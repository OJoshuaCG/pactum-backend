from sqlalchemy import Boolean, Enum, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class ContractSubmission(Base, TimestampMixin):
    __tablename__ = "contract_submissions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(
        ForeignKey("tenants.id"), nullable=False, index=True
    )
    contract_id: Mapped[int] = mapped_column(
        ForeignKey("contracts.id"), nullable=False, index=True
    )
    template_id: Mapped[int] = mapped_column(
        ForeignKey("contract_templates.id"), nullable=False
    )
    sent_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    client_id: Mapped[int | None] = mapped_column(
        ForeignKey("clients.id", ondelete="SET NULL"), nullable=True, index=True
    )
    access_token: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    status: Mapped[str] = mapped_column(
        Enum("pending", "in_progress", "completed", "expired", "cancelled"),
        nullable=False,
        server_default="pending",
    )
    current_step: Mapped[int] = mapped_column(nullable=False, server_default="1")
    client_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    client_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    expires_at: Mapped[str | None] = mapped_column(nullable=True)
    submitted_at: Mapped[str | None] = mapped_column(nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(500), nullable=True)

    field_values: Mapped[list["SubmissionFieldValue"]] = relationship(
        back_populates="submission", cascade="all, delete-orphan"
    )
    files: Mapped[list["SubmissionFile"]] = relationship(
        back_populates="submission", cascade="all, delete-orphan"
    )
    signatures: Mapped[list["SubmissionSignature"]] = relationship(
        back_populates="submission", cascade="all, delete-orphan"
    )
    documents: Mapped[list["GeneratedDocument"]] = relationship(
        back_populates="submission", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<ContractSubmission(id={self.id}, status='{self.status}')>"


class SubmissionFieldValue(Base, TimestampMixin):
    __tablename__ = "submission_field_values"
    __table_args__ = (
        UniqueConstraint("submission_id", "field_id", name="uq_submission_field"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    submission_id: Mapped[int] = mapped_column(
        ForeignKey("contract_submissions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    field_id: Mapped[int] = mapped_column(
        ForeignKey("contract_fields.id"), nullable=False
    )
    value: Mapped[str | None] = mapped_column(Text, nullable=True)

    submission: Mapped["ContractSubmission"] = relationship(back_populates="field_values")

    def __repr__(self) -> str:
        return f"<SubmissionFieldValue(submission_id={self.submission_id}, field_id={self.field_id})>"


class SubmissionFile(Base):
    __tablename__ = "submission_files"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    submission_id: Mapped[int] = mapped_column(
        ForeignKey("contract_submissions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    field_id: Mapped[int] = mapped_column(
        ForeignKey("contract_fields.id"), nullable=False
    )
    original_name: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(500), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    size_bytes: Mapped[int] = mapped_column(nullable=False)
    created_at: Mapped[str] = mapped_column(nullable=False, server_default="CURRENT_TIMESTAMP")

    submission: Mapped["ContractSubmission"] = relationship(back_populates="files")

    def __repr__(self) -> str:
        return f"<SubmissionFile(id={self.id}, original_name='{self.original_name}')>"


class SubmissionSignature(Base):
    __tablename__ = "submission_signatures"
    __table_args__ = (
        UniqueConstraint("submission_id", "field_id", name="uq_signature_field"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    submission_id: Mapped[int] = mapped_column(
        ForeignKey("contract_submissions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    field_id: Mapped[int] = mapped_column(
        ForeignKey("contract_fields.id"), nullable=False
    )
    image_path: Mapped[str] = mapped_column(String(500), nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    signed_at: Mapped[str] = mapped_column(nullable=False, server_default="CURRENT_TIMESTAMP")

    submission: Mapped["ContractSubmission"] = relationship(back_populates="signatures")

    def __repr__(self) -> str:
        return f"<SubmissionSignature(id={self.id}, field_id={self.field_id})>"


class GeneratedDocument(Base):
    __tablename__ = "generated_documents"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    submission_id: Mapped[int] = mapped_column(
        ForeignKey("contract_submissions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    tenant_id: Mapped[int] = mapped_column(
        ForeignKey("tenants.id"), nullable=False, index=True
    )
    format: Mapped[str] = mapped_column(
        Enum("pdf", "docx"), nullable=False, server_default="pdf"
    )
    stored_path: Mapped[str] = mapped_column(String(500), nullable=False)
    size_bytes: Mapped[int] = mapped_column(nullable=False, server_default="0")
    generated_at: Mapped[str] = mapped_column(nullable=False, server_default="CURRENT_TIMESTAMP")

    submission: Mapped["ContractSubmission"] = relationship(back_populates="documents")

    def __repr__(self) -> str:
        return f"<GeneratedDocument(id={self.id}, format='{self.format}')>"
