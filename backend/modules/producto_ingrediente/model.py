"""
Tabla intermedia N:N entre Producto e Ingrediente.

Campo extra: es_removible (si el cliente puede quitar este ingrediente al pedir).
"""
from typing import Optional
from sqlmodel import Field, Relationship, SQLModel

from modules.ingrediente.model import Ingrediente
from modules.producto.model import Producto


class ProductoIngrediente(SQLModel, table=True):
    __tablename__ = "producto_ingrediente"

    # Clave primaria compuesta (producto_id + ingrediente_id)
    producto_id: Optional[int] = Field(
        default=None, foreign_key="producto.id", primary_key=True
    )
    ingrediente_id: Optional[int] = Field(
        default=None, foreign_key="ingrediente.id", primary_key=True
    )

    # Campo extra: ¿el cliente puede quitar este ingrediente?
    es_removible: bool = Field(default=False)

    # Relationships bidireccionales
    producto: Optional[Producto] = Relationship(back_populates="ingredientes")
    ingrediente: Optional[Ingrediente] = Relationship(back_populates="productos")
