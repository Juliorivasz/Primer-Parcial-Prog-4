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


class IngredienteCreate(IngredienteBase):
    """Se usa en POST /ingredientes."""
    pass


class IngredienteUpdate(SQLModel):
    """Actualización parcial — todos los campos opcionales."""
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=100)
    descripcion: Optional[str] = Field(default=None)
    es_alergeno: Optional[bool] = None


class IngredienteRead(IngredienteBase):
    """Respuesta estándar con id."""
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
