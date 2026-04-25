"""
Schemas de Categoría.

Define qué datos se reciben (Create/Update) y qué se devuelve (Read).
"""
from typing import List, Optional
from datetime import datetime
from sqlmodel import Field, SQLModel


# --- Base (campos compartidos) ---

class CategoriaBase(SQLModel):
    nombre: str = Field(min_length=2, max_length=100, description="Nombre de la categoría")
    descripcion: Optional[str] = Field(default=None, description="Descripción opcional")
    imagen_url: Optional[str] = Field(default=None, description="URL de la imagen")
    parent_id: Optional[int] = Field(default=None, description="ID de la categoría padre")


# --- Schemas de entrada ---

class CategoriaCreate(CategoriaBase):
    """Se usa en POST /categorias — requiere nombre."""
    pass


class CategoriaUpdate(SQLModel):
    """Actualización parcial (PATCH). Todos los campos opcionales."""
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=100)
    descripcion: Optional[str] = Field(default=None)
    imagen_url: Optional[str] = Field(default=None)
    parent_id: Optional[int] = Field(default=None)


# --- Schemas de salida (response_model) ---

class CategoriaRead(CategoriaBase):
    """Respuesta básica: incluye el id generado por la DB."""
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


class ProductoEnCategoriaRead(SQLModel):
    """Vista simplificada de Producto para anidar dentro de Categoría."""
    id: int
    nombre: str
    precio_base: float
    disponible: bool


class CategoriaReadWithProductos(CategoriaRead):
    """Respuesta detallada: incluye lista de productos vinculados."""
    productos_vinculados: List[ProductoEnCategoriaRead] = []
