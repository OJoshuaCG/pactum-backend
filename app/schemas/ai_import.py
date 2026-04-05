from pydantic import BaseModel
from typing import Any


class AIImportJobOut(BaseModel):
    id: int
    tenant_id: int
    requested_by: int
    original_file_name: str
    mime_type: str
    status: str
    result_contract_id: int | None
    ai_suggestion: Any | None
    error_message: str | None
    started_at: str | None
    completed_at: str | None
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
