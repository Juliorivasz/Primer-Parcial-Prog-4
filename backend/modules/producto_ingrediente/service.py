"""
Servicio de ProductoIngrediente.
Maneja el vínculo N:N entre Producto e Ingrediente.
"""
from typing import List
from fastapi import HTTPException, status
from sqlmodel import Session, select

from modules.ingrediente.model import Ingrediente
from modules.producto.model import Producto
from modules.producto_ingrediente.model import ProductoIngrediente
from modules.producto_ingrediente.schema import (
    ProductoIngredienteCreate,
    ProductoIngredienteUpdate,
)


def _get_producto_or_404(session: Session, producto_id: int) -> Producto:
    producto = session.get(Producto, producto_id)
    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con id {producto_id} no encontrado.",
        )
    return producto


def _get_ingrediente_or_404(session: Session, ingrediente_id: int) -> Ingrediente:
    ingrediente = session.get(Ingrediente, ingrediente_id)
    if not ingrediente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ingrediente con id {ingrediente_id} no encontrado.",
        )
    return ingrediente


def _get_vinculo_or_404(
    session: Session, producto_id: int, ingrediente_id: int
) -> ProductoIngrediente:
    vinculo = session.get(ProductoIngrediente, (producto_id, ingrediente_id))
    if not vinculo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vínculo producto-ingrediente no encontrado.",
        )
    return vinculo


def get_ingredientes_de_producto(
    session: Session, producto_id: int
) -> List[ProductoIngrediente]:
    _get_producto_or_404(session, producto_id)
    statement = select(ProductoIngrediente).where(
        ProductoIngrediente.producto_id == producto_id
    )
    return list(session.exec(statement).all())


def add_ingrediente(
    session: Session, producto_id: int, data: ProductoIngredienteCreate
) -> ProductoIngrediente:
    _get_producto_or_404(session, producto_id)
    _get_ingrediente_or_404(session, data.ingrediente_id)

    # Verificar que no exista ya
    existing = session.get(ProductoIngrediente, (producto_id, data.ingrediente_id))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este ingrediente ya está vinculado al producto.",
        )

    vinculo = ProductoIngrediente(
        producto_id=producto_id,
        ingrediente_id=data.ingrediente_id,
        es_removible=data.es_removible,
    )
    session.add(vinculo)
    session.commit()
    session.refresh(vinculo)
    return vinculo


def update_ingrediente(
    session: Session,
    producto_id: int,
    ingrediente_id: int,
    data: ProductoIngredienteUpdate,
) -> ProductoIngrediente:
    vinculo = _get_vinculo_or_404(session, producto_id, ingrediente_id)
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(vinculo, key, value)
    session.add(vinculo)
    session.commit()
    session.refresh(vinculo)
    return vinculo


def remove_ingrediente(
    session: Session, producto_id: int, ingrediente_id: int
) -> None:
    vinculo = _get_vinculo_or_404(session, producto_id, ingrediente_id)
    session.delete(vinculo)
    session.commit()
