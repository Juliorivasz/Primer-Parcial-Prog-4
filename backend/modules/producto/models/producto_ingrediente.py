"""
producto_ingrediente.py

Tabla intermedia entre Producto e Ingrediente.
Atributo propio: es_removible (el cliente puede pedir que se quite este ingrediente).

El módulo producto es dueño de esta relación porque es_removible
tiene sentido desde la perspectiva del producto en el menú.
"""
from typing import TYPE_CHECKING, Optional
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from modules.producto.models.producto import Producto
    from modules.ingrediente.model import Ingrediente


class ProductoIngrediente(SQLModel, table=True):
    __tablename__ = "producto_ingrediente"

    # Clave primaria compuesta
    producto_id: Optional[int] = Field(
        default=None, foreign_key="producto.id", primary_key=True
    )
    ingrediente_id: Optional[int] = Field(
        default=None, foreign_key="ingrediente.id", primary_key=True
    )

    es_removible: bool = Field(default=False)

    # Relationships (forward refs en string para evitar circular imports)
    producto: Optional["Producto"] = Relationship(back_populates="ingredientes")
    ingrediente: Optional["Ingrediente"] = Relationship(back_populates="productos")
