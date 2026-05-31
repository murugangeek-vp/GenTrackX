from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from backend.app.core.config import settings
from backend.app.core.database import engine, Base
from backend.app.api.auth import router as auth_router
from backend.app.api.projects import router as projects_router
from backend.app.api.requirements import router as requirements_router
from backend.app.api.reviews import router as reviews_router
from backend.app.api.support import router as support_router
from backend.app.api.copilot import router as copilot_router
from backend.app.api.settings import router as settings_router
from backend.app.api.observability import router as observability_router

# Create DB Tables on Startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="EAARW Platform API",
    description="Enterprise Agentic AI Architecture Review Workbook Platform APIs",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers under version 1 prefix
api_prefix = "/api/v1"
app.include_router(auth_router, prefix=api_prefix)
app.include_router(projects_router, prefix=api_prefix)
app.include_router(requirements_router, prefix=api_prefix)
app.include_router(reviews_router, prefix=api_prefix)
app.include_router(support_router, prefix=api_prefix)
app.include_router(copilot_router, prefix=api_prefix)
app.include_router(settings_router, prefix=api_prefix)
app.include_router(observability_router)  # Mounted at root for scraping (/metrics)

# Get absolute path for static files
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
os.makedirs(static_dir, exist_ok=True)

# Mount static files at /static
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def read_root():
    index_file = os.path.join(static_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "EAARW Platform API Running. Static Web UI not created yet. Please check /docs for OpenAPI specs."}
