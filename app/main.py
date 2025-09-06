from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .routers import auth as auth_router
from .routers import superadmin as superadmin_router
from .routers import tenant as tenant_router

app = FastAPI(title=settings.APP_NAME)

# CORS for future frontend dev server (e.g., Vite on 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router, prefix=settings.API_PREFIX)
app.include_router(superadmin_router.router, prefix=settings.API_PREFIX)
app.include_router(tenant_router.router, prefix=settings.API_PREFIX)

@app.get("/health")
def health():
    return {"status": "ok"}

# ---- OpenAPI customization: title, description, tags, JWT security ----
from fastapi.openapi.utils import get_openapi

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=f"{settings.APP_NAME} API",
        version="0.1.0",
        description=(
            "Multi-tenant Business Email System API.\n\n"
            "Includes authentication (JWT), SuperAdmin company management, and Tenant employee management."
        ),
        routes=app.routes,
        tags=[
            {"name": "auth", "description": "Authentication: signup, login, refresh, and current user."},
            {"name": "superadmin", "description": "SuperAdmin operations: manage companies."},
            {"name": "tenant", "description": "Tenant operations: manage employees and company info."},
        ],
    )
    openapi_schema.setdefault("components", {}).setdefault("securitySchemes", {})["BearerAuth"] = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }
    # Apply BearerAuth by default to all operations except the explicitly public ones (login/signup/health/refresh/superadmin auth)
    for path, path_item in openapi_schema.get("paths", {}).items():
        for method, operation in list(path_item.items()):
            op_id = (operation.get("operationId") or "").lower()
            is_public = (
                path.startswith("/api/auth/login") or
                path.startswith("/api/auth/signup") or
                path.startswith("/api/auth/refresh") or
                path.startswith("/health") or
                path.startswith("/api/auth/superadmin/login") or
                path.startswith("/api/auth/superadmin/signup")
            )
            if not is_public:
                security = operation.get("security", [])
                security.append({"BearerAuth": []})
                operation["security"] = security
    openapi_schema["servers"] = [{"url": "http://localhost:8000", "description": "Local dev"}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi