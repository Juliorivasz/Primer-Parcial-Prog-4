"""
Router de ProductoCategoria.
Rutas anidadas bajo /productos/{producto_id}/categorias.
"""
from typing import Annotated, List
from fastapi import APIRouter, Depends, Path, status
from sqlmodel import Session

from database import get_session
from modules.producto_categoria import service
from modules.producto_categoria.schema import (
    ProductoCategoriaCreate,
    ProductoCategoriaRead,
)

router = APIRouter(
    prefix="/productos/{producto_id}/categorias",
    tags=["Productos → Categorías"],
)

SessionDep = Annotated[Session, Depends(get_session)]
ProductoIdDep = Annotated[int, Path(ge=1, description="ID del producto")]


@router.get("/", response_model=List[ProductoCategoriaRead])
def list_categorias_de_producto(
    session: SessionDep,
    producto_id: ProductoIdDep,
):
    """Lista las categorías de un producto (incluida la principal)."""
    return service.get_categorias_de_producto(session, producto_id)


@router.post("/", response_model=ProductoCategoriaRead, status_code=status.HTTP_201_CREATED)
def add_categoria_a_producto(
    session: SessionDep,
    producto_id: ProductoIdDep,
    data: ProductoCategoriaCreate,
):
    """Vincula una categoría a un producto. Puede marcarse como principal."""
    return service.add_categoria(session, producto_id, data)


@router.patch("/{categoria_id}/set-principal", response_model=ProductoCategoriaRead)
def set_categoria_principal(
    session: SessionDep,
    producto_id: ProductoIdDep,
    categoria_id: Annotated[int, Path(ge=1)],
):
    """Establece una categoría como la principal del producto."""
    return service.set_principal(session, producto_id, categoria_id)


@router.delete("/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_categoria_de_producto(
    session: SessionDep,
    producto_id: ProductoIdDep,
    categoria_id: Annotated[int, Path(ge=1)],
):
    """Desvincula una categoría de un producto."""
    service.remove_categoria(session, producto_id, categoria_id)
