from pydantic import BaseModel, EmailStr, Field
from pydantic.alias_generators import to_camel
from typing import Any


class ClientOut(BaseModel):
    id: int
    tenant_id: int
    email: str
    full_name: str
    phone: str | None = None
    # El ORM usa metadata_ para evitar conflicto con el builtin de Python.
    # validation_alias hace que Pydantic lea el atributo metadata_ del objeto ORM
    # y lo exponga como "metadata" en el JSON de salida.
    metadata: Any | None = Field(None, validation_alias="metadata_")

    model_config = {"from_attributes": True, "populate_by_name": True}

    created_at: str
    updated_at: str


class ClientCreate(BaseModel):
    tenant_id: int
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=150)
    phone: str | None = Field(None, max_length=30)
    metadata: dict | None = None


class ClientUpdate(BaseModel):
    email: EmailStr | None = None
    full_name: str | None = Field(None, min_length=1, max_length=150)
    phone: str | None = Field(None, max_length=30)
    metadata: dict | None = None
