"""
Modelo de Categoría.

Relaciones:
  - Auto-referencial (parent_id) → categorías jerárquicas
  - N:N con Producto (vía ProductoCategoria)
"""
from typing import TYPE_CHECKING, List, Optional
from datetime import datetime
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from modules.producto_categoria.model import ProductoCategoria


class Categoria(SQLModel, table=True):
    __tablename__ = "categoria"

    id: Optional[int] = Field(default=None, primary_key=True)

    # FK auto-referencial: categoría padre (jerarquía)
    parent_id: Optional[int] = Field(default=None, foreign_key="categoria.id")

    nombre: str = Field(min_length=2, max_length=100, unique=True, index=True)
    descripcion: Optional[str] = Field(default=None)
    imagen_url: Optional[str] = Field(default=None)

    # Timestamps
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = Field(default=None)

    # Relación auto-referencial
    parent: Optional["Categoria"] = Relationship(
        back_populates="children",
        sa_relationship_kwargs={"remote_side": "Categoria.id"},
    )
    children: List["Categoria"] = Relationship(back_populates="parent")

    # Relación N:N con Producto (vía tabla intermedia)
    productos: List["ProductoCategoria"] = Relationship(back_populates="categoria")
