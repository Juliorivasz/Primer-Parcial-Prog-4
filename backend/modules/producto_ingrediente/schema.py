"""
Schemas de ProductoIngrediente (tabla intermedia N:N).
"""
from typing import Optional
from sqlmodel import Field, SQLModel


class ProductoIngredienteCreate(SQLModel):
    """Se usa al agregar un ingrediente a un producto."""
    ingrediente_id: int = Field(description="ID del ingrediente a vincular")
    es_removible: bool = Field(default=False, description="¿El cliente puede quitar este ingrediente?")


class ProductoIngredienteUpdate(SQLModel):
    """Permite actualizar es_removible."""
    es_removible: Optional[bool] = Field(default=None)


class ProductoIngredienteRead(SQLModel):
    """Respuesta completa del vínculo."""
    producto_id: int
    ingrediente_id: int
    es_removible: bool
