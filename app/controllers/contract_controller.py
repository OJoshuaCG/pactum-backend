from app.exceptions import AppHttpException
from app.models.contract import Contract, ContractField, ContractStep, ContractTemplate, FieldOption
from app.models.contract_model import ContractModel


class ContractController:
    def __init__(self):
        self.model = ContractModel()

    # ── Contracts ─────────────────────────────────────────────────────────────

    def list_contracts(
        self, tenant_id: int, status: str | None = None,
        limit: int = 50, offset: int = 0,
    ) -> list[Contract]:
        return self.model.find_all(tenant_id, status=status, limit=limit, offset=offset)

    def get_contract(self, contract_id: int) -> Contract:
        contract = self.model.find_by_id(contract_id)
        if not contract:
            raise AppHttpException("Contrato no encontrado", 404, {"contract_id": contract_id})
        return contract

    def create_contract(self, data: dict) -> Contract:
        if self.model.find_by_slug(data["tenant_id"], data["slug"]):
            raise AppHttpException("El slug ya está en uso en este tenant", 409, {"slug": data["slug"]})
        return self.model.create(data)

    def update_contract(self, contract_id: int, data: dict) -> Contract:
        self.get_contract(contract_id)
        return self.model.update(contract_id, data)

    def update_status(self, contract_id: int, status: str) -> Contract:
        self.get_contract(contract_id)
        if status == "active":
            if not self.model.find_current_template(contract_id):
                raise AppHttpException(
                    "El contrato debe tener un template antes de publicarse", 422,
                    {"contract_id": contract_id},
                )
            if not self.model.find_steps(contract_id):
                raise AppHttpException(
                    "El contrato debe tener al menos un paso antes de publicarse", 422,
                    {"contract_id": contract_id},
                )
        return self.model.update(contract_id, {"status": status})

    def delete_contract(self, contract_id: int) -> None:
        contract = self.get_contract(contract_id)
        if contract.status == "active":
            raise AppHttpException(
                "No se puede eliminar un contrato activo. Archívalo primero.", 422,
                {"contract_id": contract_id},
            )
        self.model.delete(contract_id)

    def count(self, tenant_id: int, status: str | None = None) -> int:
        return self.model.count(tenant_id, status)

    # ── Steps ─────────────────────────────────────────────────────────────────

    def list_steps(self, contract_id: int) -> list[ContractStep]:
        self.get_contract(contract_id)
        return self.model.find_steps(contract_id)

    def get_step(self, step_id: int) -> ContractStep:
        step = self.model.find_step_by_id(step_id)
        if not step:
            raise AppHttpException("Paso no encontrado", 404, {"step_id": step_id})
        return step

    def create_step(self, contract_id: int, data: dict) -> ContractStep:
        self.get_contract(contract_id)
        return self.model.create_step(contract_id, data)

    def update_step(self, step_id: int, data: dict) -> ContractStep:
        self.get_step(step_id)
        return self.model.update_step(step_id, data)

    def delete_step(self, step_id: int) -> None:
        self.get_step(step_id)
        self.model.delete_step(step_id)

    def reorder_steps(self, contract_id: int, steps: list[dict]) -> list[ContractStep]:
        self.get_contract(contract_id)
        self.model.reorder_steps(steps)
        return self.model.find_steps(contract_id)

    # ── Fields ────────────────────────────────────────────────────────────────

    def list_fields(self, step_id: int) -> list[ContractField]:
        self.get_step(step_id)
        return self.model.find_fields(step_id)

    def get_field(self, field_id: int) -> ContractField:
        field = self.model.find_field_by_id(field_id)
        if not field:
            raise AppHttpException("Campo no encontrado", 404, {"field_id": field_id})
        return field

    def create_field(self, step_id: int, data: dict) -> ContractField:
        step = self.get_step(step_id)
        if self.model.find_field_by_variable(step.contract_id, data["variable_name"]):
            raise AppHttpException(
                "El variable_name ya existe en este contrato", 409,
                {"variable_name": data["variable_name"]},
            )
        return self.model.create_field(step_id, data)

    def update_field(self, field_id: int, data: dict) -> ContractField:
        self.get_field(field_id)
        return self.model.update_field(field_id, data)

    def delete_field(self, field_id: int) -> None:
        self.get_field(field_id)
        self.model.delete_field(field_id)

    # ── Field Options ─────────────────────────────────────────────────────────

    def list_options(self, field_id: int) -> list[FieldOption]:
        self.get_field(field_id)
        return self.model.find_options(field_id)

    def get_option(self, option_id: int) -> FieldOption:
        option = self.model.find_option_by_id(option_id)
        if not option:
            raise AppHttpException("Opción no encontrada", 404, {"option_id": option_id})
        return option

    def create_option(self, field_id: int, data: dict) -> FieldOption:
        field = self.get_field(field_id)
        if field.field_type not in ("select", "radio", "checkbox"):
            raise AppHttpException(
                "Solo campos de tipo select, radio o checkbox pueden tener opciones", 422,
                {"field_type": field.field_type},
            )
        return self.model.create_option(field_id, data)

    def update_option(self, option_id: int, data: dict) -> FieldOption:
        self.get_option(option_id)
        return self.model.update_option(option_id, data)

    def delete_option(self, option_id: int) -> None:
        self.get_option(option_id)
        self.model.delete_option(option_id)

    # ── Templates ─────────────────────────────────────────────────────────────

    def list_templates(self, contract_id: int) -> list[ContractTemplate]:
        self.get_contract(contract_id)
        return self.model.find_templates(contract_id)

    def get_current_template(self, contract_id: int) -> ContractTemplate:
        self.get_contract(contract_id)
        template = self.model.find_current_template(contract_id)
        if not template:
            raise AppHttpException(
                "El contrato no tiene template activo", 404, {"contract_id": contract_id}
            )
        return template

    def create_template(self, contract_id: int, created_by: int, content: str) -> ContractTemplate:
        self.get_contract(contract_id)
        return self.model.create_template(contract_id, created_by, content)
