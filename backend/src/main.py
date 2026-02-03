# -*- coding: utf-8 -*-
from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.api.endpoints import documents, auth, users
from src.core.config import settings
from src.infrastructure.database import Base, engine, SessionLocal
from src.services.bootstrap_service import run_bootstrap


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    應用程式生命週期管理。
    啟動時初始化資料庫和系統資源。
    """
    # Startup: Create tables and run bootstrap
    Base.metadata.create_all(bind=engine)

    # Run system bootstrap
    db = SessionLocal()
    try:
        result = run_bootstrap(db)
        if result.get("superadmin_created"):
            print("✅ System initialized: SuperAdmin created")
        elif result.get("message"):
            print(f"ℹ️ {result['message']}")
    finally:
        db.close()

    yield  # Application runs

    # Shutdown: cleanup if needed
    print("🔄 Shutting down...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

# CORS Configuration
from fastapi.middleware.cors import CORSMiddleware

origins = [
    "http://localhost:5173",  # Frontend Dev with Vite
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://localhost:8010",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(documents.router, prefix="/documents", tags=["documents"])
app.include_router(users.router, prefix="/users", tags=["users"])


@app.get("/")
def read_root():
    return {"message": "Welcome to Knowledge Management Platform API"}
