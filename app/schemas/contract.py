from pydantic import BaseModel, Field
from typing import Any, Literal


# ── Contract ─────────────────────────────────────────────────────────────────

class ContractOut(BaseModel):
    id: int
    tenant_id: int
    created_by: int
    name: str
    description: str | None
    slug: str
    status: str
    settings: Any | None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class ContractCreate(BaseModel):
    tenant_id: int
    created_by: int
    name: str = Field(..., min_length=1, max_length=200)
    description: str | None = None
    slug: str = Field(..., min_length=1, max_length=100, pattern=r"^[a-z0-9\-]+$")
    settings: dict | None = None


class ContractUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = None
    settings: dict | None = None


class ContractStatusUpdate(BaseModel):
    status: Literal["draft", "active", "archived"]


# ── Contract Step ─────────────────────────────────────────────────────────────

class StepOut(BaseModel):
    id: int
    contract_id: int
    name: str
    description: str | None
    icon: str | None
    sort_order: int
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class StepCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    description: str | None = None
    icon: str | None = Field(None, max_length=50)
    sort_order: int = 0


class StepUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=150)
    description: str | None = None
    icon: str | None = Field(None, max_length=50)
    sort_order: int | None = None


class StepsReorder(BaseModel):
    # Lista de {step_id, sort_order}
    steps: list[dict[str, int]]


# ── Contract Field ────────────────────────────────────────────────────────────

FIELD_TYPES = Literal[
    "text", "number", "email", "phone", "date",
    "select", "radio", "checkbox", "textarea",
    "file", "signature"
]


class FieldOptionOut(BaseModel):
    id: int
    field_id: int
    label: str
    value: str
    sort_order: int

    model_config = {"from_attributes": True}


class FieldOptionCreate(BaseModel):
    label: str = Field(..., min_length=1, max_length=200)
    value: str = Field(..., min_length=1, max_length=200)
    sort_order: int = 0


class FieldOptionUpdate(BaseModel):
    label: str | None = Field(None, min_length=1, max_length=200)
    value: str | None = Field(None, min_length=1, max_length=200)
    sort_order: int | None = None


class FieldOut(BaseModel):
    id: int
    step_id: int
    variable_name: str
    label: str
    placeholder: str | None
    help_text: str | None
    field_type: str
    is_required: bool
    validation_rules: Any | None
    sort_order: int
    options: list[FieldOptionOut] = []
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class FieldCreate(BaseModel):
    variable_name: str = Field(..., min_length=1, max_length=100, pattern=r"^[a-z_][a-z0-9_]*$")
    label: str = Field(..., min_length=1, max_length=200)
    placeholder: str | None = Field(None, max_length=300)
    help_text: str | None = Field(None, max_length=500)
    field_type: FIELD_TYPES
    is_required: bool = False
    validation_rules: dict | None = None
    sort_order: int = 0


class FieldUpdate(BaseModel):
    label: str | None = Field(None, min_length=1, max_length=200)
    placeholder: str | None = Field(None, max_length=300)
    help_text: str | None = Field(None, max_length=500)
    is_required: bool | None = None
    validation_rules: dict | None = None
    sort_order: int | None = None


# ── Contract Template ─────────────────────────────────────────────────────────

class TemplateOut(BaseModel):
    id: int
    contract_id: int
    created_by: int
    content: str
    version: int
    is_current: bool
    created_at: str

    model_config = {"from_attributes": True}


class TemplateCreate(BaseModel):
    created_by: int
    content: str = Field(..., min_length=1)
