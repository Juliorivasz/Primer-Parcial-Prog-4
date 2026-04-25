"""
Router de ProductoIngrediente.
Rutas anidadas bajo /productos/{producto_id}/ingredientes.
"""
from typing import Annotated, List
from fastapi import APIRouter, Depends, Path, status
from sqlmodel import Session

from database import get_session
from modules.producto_ingrediente import service
from modules.producto_ingrediente.schema import (
    ProductoIngredienteCreate,
    ProductoIngredienteRead,
    ProductoIngredienteUpdate,
)

router = APIRouter(
    prefix="/productos/{producto_id}/ingredientes",
    tags=["Productos → Ingredientes"],
)

SessionDep = Annotated[Session, Depends(get_session)]
ProductoIdDep = Annotated[int, Path(ge=1, description="ID del producto")]


@router.get("/", response_model=List[ProductoIngredienteRead])
def list_ingredientes_de_producto(
    session: SessionDep,
    producto_id: ProductoIdDep,
):
    """Lista todos los ingredientes de un producto."""
    return service.get_ingredientes_de_producto(session, producto_id)


@router.post("/", response_model=ProductoIngredienteRead, status_code=status.HTTP_201_CREATED)
def add_ingrediente_a_producto(
    session: SessionDep,
    producto_id: ProductoIdDep,
    data: ProductoIngredienteCreate,
):
    """Vincula un ingrediente a un producto con flag es_removible."""
    return service.add_ingrediente(session, producto_id, data)


@router.patch("/{ingrediente_id}", response_model=ProductoIngredienteRead)
def update_ingrediente_de_producto(
    session: SessionDep,
    producto_id: ProductoIdDep,
    ingrediente_id: Annotated[int, Path(ge=1)],
    data: ProductoIngredienteUpdate,
):
    """Actualiza es_removible de un ingrediente en un producto."""
    return service.update_ingrediente(session, producto_id, ingrediente_id, data)


@router.delete("/{ingrediente_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_ingrediente_de_producto(
    session: SessionDep,
    producto_id: ProductoIdDep,
    ingrediente_id: Annotated[int, Path(ge=1)],
):
    """Desvincula un ingrediente de un producto."""
    service.remove_ingrediente(session, producto_id, ingrediente_id)
