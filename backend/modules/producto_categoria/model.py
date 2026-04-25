"""
Tabla intermedia N:N entre Producto y Categoría.

Campo extra: es_principal (marca cuál es la categoría principal del producto).
"""
from typing import Optional
from datetime import datetime
from sqlmodel import Field, Relationship, SQLModel

from modules.categoria.model import Categoria
from modules.producto.model import Producto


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

    # Relationships
    producto: Optional[Producto] = Relationship(
        back_populates="categorias"
    )
    categoria: Optional[Categoria] = Relationship(
        back_populates="productos"
    )
