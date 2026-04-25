"""
Modelo de Producto (Sabor en el diagrama).

Relaciones:
  - N:N con Categoría (vía ProductoCategoria, con es_principal)
  - N:N con Ingrediente (vía ProductoIngrediente, con es_removible)
"""
from typing import TYPE_CHECKING, List, Optional
from datetime import datetime
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from modules.producto_categoria.model import ProductoCategoria
    from modules.producto_ingrediente.model import ProductoIngrediente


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

    # --- Relación N:N con Ingrediente (tabla intermedia con es_removible) ---
    ingredientes: List["ProductoIngrediente"] = Relationship(
        back_populates="producto"
    )

    # --- Relación N:N con Categoría (incluye la principal con es_principal=True) ---
    categorias: List["ProductoCategoria"] = Relationship(
        back_populates="producto"
    )
