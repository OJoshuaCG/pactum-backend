import secrets

from sqlalchemy import func, select, update
from sqlalchemy.orm import selectinload

from app.core.session import get_db
from app.models.contract import (
    Contract,
    ContractField,
    ContractStep,
    ContractTemplate,
    FieldOption,
)


class ContractModel:
    # ── Contracts ─────────────────────────────────────────────────────────────

    def find_all(
        self, tenant_id: int, status: str | None = None,
        limit: int = 50, offset: int = 0,
    ) -> list[Contract]:
        with get_db() as session:
            q = (
                select(Contract)
                .where(Contract.tenant_id == tenant_id)
                .order_by(Contract.created_at.desc())
                .limit(limit)
                .offset(offset)
            )
            if status:
                q = q.where(Contract.status == status)
            return list(session.scalars(q).all())

    def find_by_id(self, contract_id: int) -> Contract | None:
        with get_db() as session:
            return session.get(Contract, contract_id)

    def find_by_slug(self, tenant_id: int, slug: str) -> Contract | None:
        with get_db() as session:
            return session.scalar(
                select(Contract).where(
                    Contract.tenant_id == tenant_id,
                    Contract.slug == slug,
                )
            )

    def create(self, data: dict) -> Contract:
        with get_db() as session:
            contract = Contract(**data)
            session.add(contract)
            session.flush()
            return contract

    def update(self, contract_id: int, data: dict) -> Contract | None:
        with get_db() as session:
            contract = session.get(Contract, contract_id)
            if not contract:
                return None
            for key, value in data.items():
                setattr(contract, key, value)
            session.flush()
            return contract

    def delete(self, contract_id: int) -> None:
        with get_db() as session:
            contract = session.get(Contract, contract_id)
            if contract:
                session.delete(contract)

    def count(self, tenant_id: int, status: str | None = None) -> int:
        with get_db() as session:
            q = select(func.count()).select_from(Contract).where(Contract.tenant_id == tenant_id)
            if status:
                q = q.where(Contract.status == status)
            return session.scalar(q) or 0

    # ── Steps ─────────────────────────────────────────────────────────────────

    def find_steps(self, contract_id: int) -> list[ContractStep]:
        with get_db() as session:
            return list(
                session.scalars(
                    select(ContractStep)
                    .where(ContractStep.contract_id == contract_id)
                    .order_by(ContractStep.sort_order.asc())
                ).all()
            )

    def find_step_by_id(self, step_id: int) -> ContractStep | None:
        with get_db() as session:
            return session.get(ContractStep, step_id)

    def create_step(self, contract_id: int, data: dict) -> ContractStep:
        with get_db() as session:
            step = ContractStep(contract_id=contract_id, **data)
            session.add(step)
            session.flush()
            return step

    def update_step(self, step_id: int, data: dict) -> ContractStep | None:
        with get_db() as session:
            step = session.get(ContractStep, step_id)
            if not step:
                return None
            for key, value in data.items():
                setattr(step, key, value)
            session.flush()
            return step

    def delete_step(self, step_id: int) -> None:
        with get_db() as session:
            step = session.get(ContractStep, step_id)
            if step:
                session.delete(step)

    def reorder_steps(self, steps: list[dict]) -> None:
        with get_db() as session:
            for item in steps:
                session.execute(
                    update(ContractStep)
                    .where(ContractStep.id == item["step_id"])
                    .values(sort_order=item["sort_order"])
                )

    # ── Fields ────────────────────────────────────────────────────────────────

    def find_fields(self, step_id: int) -> list[ContractField]:
        with get_db() as session:
            return list(
                session.scalars(
                    select(ContractField)
                    .options(selectinload(ContractField.options))
                    .where(ContractField.step_id == step_id)
                    .order_by(ContractField.sort_order.asc())
                ).all()
            )

    def find_field_by_id(self, field_id: int) -> ContractField | None:
        with get_db() as session:
            return session.scalar(
                select(ContractField)
                .options(selectinload(ContractField.options))
                .where(ContractField.id == field_id)
            )

    def find_field_by_variable(self, contract_id: int, variable_name: str) -> ContractField | None:
        with get_db() as session:
            return session.scalar(
                select(ContractField)
                .join(ContractStep, ContractStep.id == ContractField.step_id)
                .where(
                    ContractStep.contract_id == contract_id,
                    ContractField.variable_name == variable_name,
                )
            )

    def create_field(self, step_id: int, data: dict) -> ContractField:
        with get_db() as session:
            field = ContractField(step_id=step_id, **data)
            session.add(field)
            session.flush()
            # Recargar con opciones (vacías en creación)
            session.refresh(field)
            return field

    def update_field(self, field_id: int, data: dict) -> ContractField | None:
        with get_db() as session:
            field = session.get(ContractField, field_id)
            if not field:
                return None
            for key, value in data.items():
                setattr(field, key, value)
            session.flush()
            return session.scalar(
                select(ContractField)
                .options(selectinload(ContractField.options))
                .where(ContractField.id == field_id)
            )

    def delete_field(self, field_id: int) -> None:
        with get_db() as session:
            field = session.get(ContractField, field_id)
            if field:
                session.delete(field)

    # ── Field Options ─────────────────────────────────────────────────────────

    def find_options(self, field_id: int) -> list[FieldOption]:
        with get_db() as session:
            return list(
                session.scalars(
                    select(FieldOption)
                    .where(FieldOption.field_id == field_id)
                    .order_by(FieldOption.sort_order.asc())
                ).all()
            )

    def find_option_by_id(self, option_id: int) -> FieldOption | None:
        with get_db() as session:
            return session.get(FieldOption, option_id)

    def create_option(self, field_id: int, data: dict) -> FieldOption:
        with get_db() as session:
            option = FieldOption(field_id=field_id, **data)
            session.add(option)
            session.flush()
            return option

    def update_option(self, option_id: int, data: dict) -> FieldOption | None:
        with get_db() as session:
            option = session.get(FieldOption, option_id)
            if not option:
                return None
            for key, value in data.items():
                setattr(option, key, value)
            session.flush()
            return option

    def delete_option(self, option_id: int) -> None:
        with get_db() as session:
            option = session.get(FieldOption, option_id)
            if option:
                session.delete(option)

    # ── Templates ─────────────────────────────────────────────────────────────

    def find_templates(self, contract_id: int) -> list[ContractTemplate]:
        with get_db() as session:
            return list(
                session.scalars(
                    select(ContractTemplate)
                    .where(ContractTemplate.contract_id == contract_id)
                    .order_by(ContractTemplate.version.desc())
                ).all()
            )

    def find_current_template(self, contract_id: int) -> ContractTemplate | None:
        with get_db() as session:
            return session.scalar(
                select(ContractTemplate).where(
                    ContractTemplate.contract_id == contract_id,
                    ContractTemplate.is_current == True,  # noqa: E712
                )
            )

    def find_template_by_id(self, template_id: int) -> ContractTemplate | None:
        with get_db() as session:
            return session.get(ContractTemplate, template_id)

    def create_template(self, contract_id: int, created_by: int, content: str) -> ContractTemplate:
        with get_db() as session:
            # Desmarcar versión actual y calcular próxima en la misma transacción
            session.execute(
                update(ContractTemplate)
                .where(ContractTemplate.contract_id == contract_id)
                .values(is_current=False)
            )
            next_version = (
                session.scalar(
                    select(func.max(ContractTemplate.version)).where(
                        ContractTemplate.contract_id == contract_id
                    )
                ) or 0
            ) + 1

            template = ContractTemplate(
                contract_id=contract_id,
                created_by=created_by,
                content=content,
                version=next_version,
                is_current=True,
            )
            session.add(template)
            session.flush()
            return template
