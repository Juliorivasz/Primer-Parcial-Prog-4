"""
producto.py

Entidad principal del módulo: Producto (Sabor en el diagrama de dominio).
Las relaciones N:N se declaran aquí como listas de filas de las tablas intermedias.
"""
from typing import TYPE_CHECKING, List, Optional
from datetime import datetime
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from modules.producto.models.producto_categoria import ProductoCategoria
    from modules.producto.models.producto_ingrediente import ProductoIngrediente


class Producto(SQLModel, table=True):
    __tablename__ = "producto"

    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(min_length=2, max_length=150, index=True)
    descripcion: Optional[str] = Field(default=None)
    precio_base: float = Field(ge=0, description="Precio base, DECIMAL(10,2)")
    imagen_url: Optional[str] = Field(default=None)
    stock_cantidad: int = Field(default=0, ge=0)
    disponible: bool = Field(default=True)

    # Timestamps
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = Field(default=None)

    # Relación N:N con Ingrediente (vía tabla intermedia ProductoIngrediente)
    ingredientes: List["ProductoIngrediente"] = Relationship(back_populates="producto")

    # Relación N:N con Categoría (vía tabla intermedia ProductoCategoria)
    categorias: List["ProductoCategoria"] = Relationship(back_populates="producto")
