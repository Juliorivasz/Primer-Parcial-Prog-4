"""
producto_categoria.py

Tabla intermedia entre Producto y Categoria.
Atributo propio: es_principal (decide la categoría principal del producto).

El módulo producto es dueño de esta relación porque es_principal
tiene sentido desde la perspectiva del producto.
"""
from typing import TYPE_CHECKING, Optional
from datetime import datetime
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from modules.producto.models.producto import Producto
    from modules.categoria.model import Categoria


class ProductoCategoria(SQLModel, table=True):
    __tablename__ = "producto_categoria"

    # Clave primaria compuesta
    producto_id: Optional[int] = Field(
        default=None, foreign_key="producto.id", primary_key=True
    )
    categoria_id: Optional[int] = Field(
        default=None, foreign_key="categoria.id", primary_key=True
    )

    es_principal: bool = Field(default=False)
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)

    # Relationships (forward refs en string para evitar circular imports)
    producto: Optional["Producto"] = Relationship(back_populates="categorias")
    categoria: Optional["Categoria"] = Relationship(back_populates="productos")
