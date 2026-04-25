"""
Schemas de ProductoCategoria (tabla intermedia N:N).
"""
from sqlmodel import Field, SQLModel


class ProductoCategoriaCreate(SQLModel):
    """Se usa al vincular una categoría a un producto."""
    categoria_id: int = Field(description="ID de la categoría a vincular")
    es_principal: bool = Field(default=False, description="¿Es la categoría principal?")


class ProductoCategoriaRead(SQLModel):
    """Respuesta con datos de la categoría vinculada."""
    categoria_id: int
    nombre: str
    es_principal: bool
