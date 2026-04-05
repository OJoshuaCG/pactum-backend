"""
Modelos ORM del proyecto — Dynamic Contracts.

TODOS los modelos deben importarse aquí para que Alembic los detecte
en la generación automática de migraciones (autogenerate).
"""

from app.models.base import Base, TimestampMixin
from app.models.subscription_plan import SubscriptionPlan
from app.models.tenant import Tenant, TenantSubscription
from app.models.user import User
from app.models.client import Client
from app.models.contract import Contract, ContractStep, ContractField, FieldOption, ContractTemplate
from app.models.submission import (
    ContractSubmission,
    SubmissionFieldValue,
    SubmissionFile,
    SubmissionSignature,
    GeneratedDocument,
)
from app.models.ai_import_job import AIImportJob

__all__ = [
    "Base",
    "TimestampMixin",
    # Plataforma
    "SubscriptionPlan",
    "Tenant",
    "TenantSubscription",
    # Usuarios y clientes
    "User",
    "Client",
    # Constructor de contratos
    "Contract",
    "ContractStep",
    "ContractField",
    "FieldOption",
    "ContractTemplate",
    # Ejecución
    "ContractSubmission",
    "SubmissionFieldValue",
    "SubmissionFile",
    "SubmissionSignature",
    "GeneratedDocument",
    # IA
    "AIImportJob",
]
