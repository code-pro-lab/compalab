from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, create_db_and_tables
from app.models import SQLModel
from app.routers import auth, companeros, conversaciones, auditoria

app = FastAPI(title="Compalab Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(companeros.router)
app.include_router(conversaciones.router)
app.include_router(auditoria.router)


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


@app.get("/")
def root():
    return {"mensaje": "Compalab backend operativo. Documentación en /docs"}


@app.get("/health")
def health():
    return {"status": "ok", "servicio": "compalab-backend", "version": "0.1.0"}


@app.get("/v1/models")
def list_models():
    return {
        "object": "list",
        "data": [
            {"id": "nemotron-3-ultra", "object": "model", "owned_by": "nvidia"},
            {"id": "qwen3-4b-thinking", "object": "model", "owned_by": "local"},
        ],
    }
