"""
Schemas de Producto.

Incluye schemas anidados para mostrar las relaciones
(categoría principal, ingredientes, categorías adicionales).
"""
from typing import List, Optional
from datetime import datetime
from sqlmodel import Field, SQLModel


class CategoriaEnProductoCreate(SQLModel):
    categoria_id: int
    es_principal: bool = False


class IngredienteEnProductoCreate(SQLModel):
    ingrediente_id: int
    es_removible: bool = False


class ProductoBase(SQLModel):
    nombre: str = Field(min_length=2, max_length=150)
    descripcion: Optional[str] = Field(default=None)
    precio_base: float = Field(ge=0, description="Precio base, debe ser >= 0")
    imagen_url: Optional[str] = Field(default=None)
    stock_cantidad: int = Field(default=0, ge=0)
    disponible: bool = Field(default=True)


class ProductoCreate(ProductoBase):
    """Se usa en POST /productos."""
    categorias: Optional[List[CategoriaEnProductoCreate]] = None
    ingredientes: Optional[List[IngredienteEnProductoCreate]] = None


class ProductoUpdate(SQLModel):
    """Actualización parcial — todos los campos opcionales."""
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=150)
    descripcion: Optional[str] = Field(default=None)
    precio_base: Optional[float] = Field(default=None, ge=0)
    imagen_url: Optional[str] = Field(default=None)
    stock_cantidad: Optional[int] = Field(default=None, ge=0)
    disponible: Optional[bool] = None
    categorias: Optional[List[CategoriaEnProductoCreate]] = None
    ingredientes: Optional[List[IngredienteEnProductoCreate]] = None


class ProductoRead(ProductoBase):
    """Respuesta básica con id."""
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


# --- Schemas anidados para la vista detallada ---

class CategoriaEnProductoRead(SQLModel):
    """Vista simplificada de Categoría para anidar en Producto."""
    id: int
    nombre: str
    es_principal: bool


class IngredienteDetalleRead(SQLModel):
    """Un ingrediente vinculado a este producto."""
    ingrediente_id: int
    nombre: str
    es_removible: bool
    es_alergeno: bool


class ProductoReadWithRelaciones(ProductoRead):
    """
    Respuesta detallada: incluye la categoría principal,
    categorías adicionales y lista de ingredientes.
    """
    categorias: List[CategoriaEnProductoRead] = []
    ingredientes: List[IngredienteDetalleRead] = []
