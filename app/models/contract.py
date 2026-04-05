from sqlalchemy import (
    JSON, Boolean, Enum, ForeignKey, SmallInteger,
    String, Text, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Contract(Base, TimestampMixin):
    __tablename__ = "contracts"
    __table_args__ = (
        UniqueConstraint("tenant_id", "slug", name="uq_contract_slug_tenant"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("draft", "active", "archived"),
        nullable=False,
        server_default="draft",
    )
    settings: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    steps: Mapped[list["ContractStep"]] = relationship(
        back_populates="contract",
        cascade="all, delete-orphan",
        order_by="ContractStep.sort_order",
    )
    templates: Mapped[list["ContractTemplate"]] = relationship(
        back_populates="contract",
        cascade="all, delete-orphan",
        order_by="ContractTemplate.version.desc()",
    )

    def __repr__(self) -> str:
        return f"<Contract(id={self.id}, name='{self.name}', status='{self.status}')>"


class ContractStep(Base, TimestampMixin):
    __tablename__ = "contract_steps"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    contract_id: Mapped[int] = mapped_column(
        ForeignKey("contracts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    icon: Mapped[str | None] = mapped_column(String(50), nullable=True)
    sort_order: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="0")

    contract: Mapped["Contract"] = relationship(back_populates="steps")
    fields: Mapped[list["ContractField"]] = relationship(
        back_populates="step",
        cascade="all, delete-orphan",
        order_by="ContractField.sort_order",
    )

    def __repr__(self) -> str:
        return f"<ContractStep(id={self.id}, name='{self.name}')>"


class ContractField(Base, TimestampMixin):
    __tablename__ = "contract_fields"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    step_id: Mapped[int] = mapped_column(
        ForeignKey("contract_steps.id", ondelete="CASCADE"), nullable=False, index=True
    )
    variable_name: Mapped[str] = mapped_column(String(100), nullable=False)
    label: Mapped[str] = mapped_column(String(200), nullable=False)
    placeholder: Mapped[str | None] = mapped_column(String(300), nullable=True)
    help_text: Mapped[str | None] = mapped_column(String(500), nullable=True)
    field_type: Mapped[str] = mapped_column(
        Enum(
            "text", "number", "email", "phone", "date",
            "select", "radio", "checkbox", "textarea",
            "file", "signature",
        ),
        nullable=False,
    )
    is_required: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="0")
    validation_rules: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    sort_order: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="0")

    step: Mapped["ContractStep"] = relationship(back_populates="fields")
    options: Mapped[list["FieldOption"]] = relationship(
        back_populates="field",
        cascade="all, delete-orphan",
        order_by="FieldOption.sort_order",
    )

    def __repr__(self) -> str:
        return f"<ContractField(id={self.id}, variable_name='{self.variable_name}')>"


class FieldOption(Base):
    __tablename__ = "field_options"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    field_id: Mapped[int] = mapped_column(
        ForeignKey("contract_fields.id", ondelete="CASCADE"), nullable=False, index=True
    )
    label: Mapped[str] = mapped_column(String(200), nullable=False)
    value: Mapped[str] = mapped_column(String(200), nullable=False)
    sort_order: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="0")

    field: Mapped["ContractField"] = relationship(back_populates="options")

    def __repr__(self) -> str:
        return f"<FieldOption(id={self.id}, value='{self.value}')>"


class ContractTemplate(Base):
    __tablename__ = "contract_templates"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    contract_id: Mapped[int] = mapped_column(
        ForeignKey("contracts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    version: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="1")
    is_current: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="1")
    created_at: Mapped[str] = mapped_column(nullable=False, server_default="CURRENT_TIMESTAMP")

    contract: Mapped["Contract"] = relationship(back_populates="templates")

    def __repr__(self) -> str:
        return f"<ContractTemplate(id={self.id}, version={self.version}, is_current={self.is_current})>"
