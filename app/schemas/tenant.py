from pydantic import BaseModel, EmailStr, Field
from typing import Any


class TenantOut(BaseModel):
    id: int
    name: str
    slug: str
    email: str
    logo_path: str | None
    settings: Any | None
    status: str
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class TenantCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    slug: str = Field(..., min_length=1, max_length=80, pattern=r"^[a-z0-9\-]+$")
    email: EmailStr
    logo_path: str | None = None
    settings: dict | None = None


class TenantUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=150)
    email: EmailStr | None = None
    logo_path: str | None = None
    settings: dict | None = None
    status: str | None = Field(None, pattern=r"^(active|suspended|cancelled)$")


class SubscriptionOut(BaseModel):
    id: int
    tenant_id: int
    plan_id: int
    status: str
    billing_cycle: str
    started_at: str | None = None
    expires_at: str | None = None
    cancelled_at: str | None = None

    model_config = {"from_attributes": True}


class SubscribeIn(BaseModel):
    plan_id: int
    billing_cycle: str = Field("monthly", pattern=r"^(monthly|yearly)$")


class TenantUsageOut(BaseModel):
    tenant_id: int
    tenant_name: str
    status: str
    plan_name: str | None
    max_contracts: int | None
    max_submissions: int | None
    max_storage_mb: int | None
    max_users: int | None
    current_users: int
    active_contracts: int
    submissions_this_month: int
    storage_used_mb: float

    model_config = {"from_attributes": True}
