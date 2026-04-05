from fastapi import APIRouter

from app.routes.v1 import test
from app.routes.v1.ai_import import router as ai_import_router
from app.routes.v1.clients import router as clients_router
from app.routes.v1.contracts import router as contracts_router
from app.routes.v1.plans import router as plans_router
from app.routes.v1.submissions import public_router, router as submissions_router
from app.routes.v1.tenants import router as tenants_router

router = APIRouter()

# ── Plataforma ──────────────────────────────────────────────────────────────
router.include_router(plans_router)
router.include_router(tenants_router)

# ── Recursos de tenant ──────────────────────────────────────────────────────
router.include_router(clients_router)
router.include_router(contracts_router)
router.include_router(submissions_router)

# ── Acceso público (wizard de firma) ───────────────────────────────────────
router.include_router(public_router)

# ── IA ──────────────────────────────────────────────────────────────────────
router.include_router(ai_import_router)

# ── Endpoints de testing y ejemplos ─────────────────────────────────────────
router.include_router(test.router)
