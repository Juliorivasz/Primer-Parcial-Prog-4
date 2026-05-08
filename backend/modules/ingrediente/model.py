"""
Modelo de Ingrediente.

Relación N:N con Producto a través de ProductoIngrediente.
Sin soft delete (deleted_at) según el diagrama de dominio.
"""
from typing import TYPE_CHECKING, List, Optional
from datetime import datetime
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from modules.producto.model import ProductoIngrediente

UNIDAD_MEDIDA_OPCIONES = ["kg", "g", "l", "ml", "unidad", "porción"]


class Ingrediente(SQLModel, table=True):
    __tablename__ = "ingrediente"

    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(min_length=2, max_length=100, unique=True, index=True)
    descripcion: Optional[str] = Field(default=None)
    es_alergeno: bool = Field(default=False)
    cantidad: float = Field(default=0.0, ge=0, description="Cantidad disponible en stock")
    unidad_medida: str = Field(default="unidad", max_length=20, description="Unidad de medida (kg, g, l, ml, unidad, porción)")

    # Timestamps (sin deleted_at — esta entidad no tiene soft delete)
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default_factory=datetime.utcnow)

    # Relationship N:N → lista de filas de la tabla intermedia
    productos: List["ProductoIngrediente"] = Relationship(
        back_populates="ingrediente"
    )
