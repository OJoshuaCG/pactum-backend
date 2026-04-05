from pydantic import BaseModel, Field
from typing import Any


class PlanOut(BaseModel):
    id: int
    name: str
    price_monthly: float
    price_yearly: float
    max_users: int
    max_contracts: int
    max_submissions: int
    max_storage_mb: int
    features: Any | None
    is_active: bool
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class PlanCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    price_monthly: float = Field(0.0, ge=0)
    price_yearly: float = Field(0.0, ge=0)
    max_users: int = Field(1, ge=1)
    max_contracts: int = Field(3, ge=1)
    max_submissions: int = Field(50, ge=1)
    max_storage_mb: int = Field(100, ge=1)
    features: dict | None = None
    is_active: bool = True


class PlanUpdate(BaseModel):
    price_monthly: float | None = Field(None, ge=0)
    price_yearly: float | None = Field(None, ge=0)
    max_users: int | None = Field(None, ge=1)
    max_contracts: int | None = Field(None, ge=1)
    max_submissions: int | None = Field(None, ge=1)
    max_storage_mb: int | None = Field(None, ge=1)
    features: dict | None = None
    is_active: bool | None = None
