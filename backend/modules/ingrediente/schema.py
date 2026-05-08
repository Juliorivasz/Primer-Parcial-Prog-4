"""
Schemas de Ingrediente.
Sin soft delete — esta entidad no tiene deleted_at.
"""
from typing import Optional
from datetime import datetime
from sqlmodel import Field, SQLModel


class IngredienteBase(SQLModel):
    nombre: str = Field(min_length=2, max_length=100)
    descripcion: Optional[str] = Field(default=None)
    es_alergeno: bool = Field(default=False, description="¿Es un alérgeno?")
    cantidad: float = Field(default=0.0, ge=0, description="Cantidad disponible en stock")
    unidad_medida: str = Field(default="unidad", max_length=20, description="kg, g, l, ml, unidad, porción")


class IngredienteCreate(IngredienteBase):
    """Se usa en POST /ingredientes."""
    pass


class IngredienteUpdate(SQLModel):
    """Actualización parcial — todos los campos opcionales."""
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=100)
    descripcion: Optional[str] = Field(default=None)
    es_alergeno: Optional[bool] = None
    cantidad: Optional[float] = Field(default=None, ge=0)
    unidad_medida: Optional[str] = Field(default=None, max_length=20)


class IngredienteRead(IngredienteBase):
    """Respuesta estándar con id."""
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
