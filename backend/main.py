"""
Punto de entrada de la API FoodStore.
Toda la configuración dinámica viene del archivo .env
"""
import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import create_db_and_tables
from modules.categoria.router import router as categoria_router
from modules.ingrediente.router import router as ingrediente_router
from modules.producto.router import router as producto_router
from modules.producto_categoria.router import router as producto_categoria_router
from modules.producto_ingrediente.router import router as producto_ingrediente_router

load_dotenv()

# --- Leer toda la config desde .env ---
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))
RELOAD = os.getenv("RELOAD", "True") == "True"
DEBUG = os.getenv("DEBUG", "False") == "True"
API_PREFIX = os.getenv("API_PREFIX", "/api/v1")
PROJECT_NAME = os.getenv("PROJECT_NAME", "FoodStore API")
VERSION = os.getenv("VERSION", "1.0.0")

# CORS_ORIGINS viene como string separado por comas: "http://a.com,http://b.com"
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Se ejecuta al iniciar el servidor: crea las tablas si no existen."""
    print("[INFO] Iniciando FoodStore API...")
    print(f"[INFO] Debug: {DEBUG} | Host: {HOST}:{PORT} | CORS: {CORS_ORIGINS}")
    create_db_and_tables()
    print("[OK] Tablas creadas/verificadas en PostgreSQL.")
    yield
    print("[INFO] Apagando servidor...")


app = FastAPI(
    title=PROJECT_NAME,
    description="API REST para gestion de una tienda de comida. Parcial 1 - Programacion 4",
    version=VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(categoria_router, prefix=API_PREFIX)
app.include_router(ingrediente_router, prefix=API_PREFIX)
app.include_router(producto_router, prefix=API_PREFIX)
app.include_router(producto_ingrediente_router, prefix=API_PREFIX)
app.include_router(producto_categoria_router, prefix=API_PREFIX)


@app.get("/", tags=["Root"])
def root():
    """Health check."""
    return {
        "message": "FoodStore API funcionando OK",
        "version": VERSION,
        "docs": "/docs",
        "debug": DEBUG,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=HOST, port=PORT, reload=RELOAD)
