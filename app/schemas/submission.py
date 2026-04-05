from pydantic import BaseModel, EmailStr, Field
from typing import Any


# ── Submission ────────────────────────────────────────────────────────────────

class SubmissionOut(BaseModel):
    id: int
    tenant_id: int
    contract_id: int
    template_id: int
    sent_by: int | None
    client_id: int | None
    access_token: str
    status: str
    current_step: int
    client_email: str | None
    client_name: str | None
    expires_at: str | None
    submitted_at: str | None
    ip_address: str | None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class SubmissionCreate(BaseModel):
    tenant_id: int
    contract_id: int
    sent_by: int | None = None
    client_id: int | None = None
    client_email: EmailStr | None = None
    client_name: str | None = Field(None, max_length=150)
    expires_at: str | None = None


class SubmissionSummaryOut(BaseModel):
    submission_id: int
    tenant_id: int
    contract_id: int
    contract_name: str
    contract_slug: str
    client_id: int | None
    client_name: str | None
    client_email: str | None
    status: str
    current_step: int
    total_steps: int
    expires_at: str | None
    submitted_at: str | None
    created_at: str
    document_id: int | None
    document_format: str | None
    document_path: str | None
    document_generated_at: str | None

    model_config = {"from_attributes": True}


# ── Public submission (no auth) ───────────────────────────────────────────────

class PublicSubmissionOut(BaseModel):
    submission_id: int
    contract_id: int
    contract_name: str
    status: str
    current_step: int
    total_steps: int
    expires_at: str | None

    model_config = {"from_attributes": True}


class StepFieldValueIn(BaseModel):
    field_id: int
    value: str | None


class StepSubmitIn(BaseModel):
    client_email: EmailStr | None = None
    client_name: str | None = Field(None, max_length=150)
    values: list[StepFieldValueIn]


# ── Submission File ───────────────────────────────────────────────────────────

class SubmissionFileOut(BaseModel):
    id: int
    submission_id: int
    field_id: int
    original_name: str
    stored_path: str
    mime_type: str
    size_bytes: int
    created_at: str

    model_config = {"from_attributes": True}


# ── Submission Signature ──────────────────────────────────────────────────────

class SubmissionSignatureOut(BaseModel):
    id: int
    submission_id: int
    field_id: int
    image_path: str
    ip_address: str | None
    signed_at: str

    model_config = {"from_attributes": True}


# ── Generated Document ────────────────────────────────────────────────────────

class GeneratedDocumentOut(BaseModel):
    id: int
    submission_id: int
    tenant_id: int
    format: str
    stored_path: str
    size_bytes: int
    generated_at: str

    model_config = {"from_attributes": True}


class GenerateDocumentIn(BaseModel):
    format: str = Field("pdf", pattern=r"^(pdf|docx)$")
