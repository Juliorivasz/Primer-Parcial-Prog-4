"""
Servicio de ProductoCategoria.
Maneja el vínculo N:N entre Producto y Categoría.
Incluye lógica de es_principal para la categoría principal.
"""
from typing import List
from fastapi import HTTPException, status
from sqlmodel import Session, select

from modules.categoria.model import Categoria
from modules.producto.model import Producto
from modules.producto_categoria.model import ProductoCategoria
from modules.producto_categoria.schema import (
    ProductoCategoriaCreate,
    ProductoCategoriaRead,
)


def get_categorias_de_producto(
    session: Session, producto_id: int
) -> List[ProductoCategoriaRead]:
    producto = session.get(Producto, producto_id)
    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con id {producto_id} no encontrado.",
        )
    statement = (
        select(ProductoCategoria, Categoria)
        .where(ProductoCategoria.producto_id == producto_id)
        .join(Categoria, ProductoCategoria.categoria_id == Categoria.id)
    )
    results = session.exec(statement).all()
    return [
        ProductoCategoriaRead(
            categoria_id=pc.categoria_id,
            nombre=cat.nombre,
            es_principal=pc.es_principal,
        )
        for pc, cat in results
    ]


def add_categoria(
    session: Session, producto_id: int, data: ProductoCategoriaCreate
) -> ProductoCategoriaRead:
    if not session.get(Producto, producto_id):
        raise HTTPException(status_code=404, detail=f"Producto {producto_id} no encontrado.")
    categoria = session.get(Categoria, data.categoria_id)
    if not categoria:
        raise HTTPException(
            status_code=404, detail=f"Categoría {data.categoria_id} no encontrada."
        )
    existing = session.get(ProductoCategoria, (producto_id, data.categoria_id))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Esta categoría ya está vinculada al producto.",
        )

    # Si se marca como principal, desmarcar la anterior
    if data.es_principal:
        _desmarcar_principal(session, producto_id)

    vinculo = ProductoCategoria(
        producto_id=producto_id,
        categoria_id=data.categoria_id,
        es_principal=data.es_principal,
    )
    session.add(vinculo)
    session.commit()
    return ProductoCategoriaRead(
        categoria_id=data.categoria_id,
        nombre=categoria.nombre,
        es_principal=data.es_principal,
    )


def set_principal(
    session: Session, producto_id: int, categoria_id: int
) -> ProductoCategoriaRead:
    """Establece una categoría como la principal del producto."""
    vinculo = session.get(ProductoCategoria, (producto_id, categoria_id))
    if not vinculo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vínculo producto-categoría no encontrado.",
        )
    categoria = session.get(Categoria, categoria_id)

    # Desmarcar la anterior principal
    _desmarcar_principal(session, producto_id)

    vinculo.es_principal = True
    session.add(vinculo)
    session.commit()
    session.refresh(vinculo)
    return ProductoCategoriaRead(
        categoria_id=categoria_id,
        nombre=categoria.nombre,
        es_principal=True,
    )


def remove_categoria(
    session: Session, producto_id: int, categoria_id: int
) -> None:
    vinculo = session.get(ProductoCategoria, (producto_id, categoria_id))
    if not vinculo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vínculo producto-categoría no encontrado.",
        )
    session.delete(vinculo)
    session.commit()


def _desmarcar_principal(session: Session, producto_id: int) -> None:
    """Desmarca la categoría principal actual del producto, si existe."""
    statement = (
        select(ProductoCategoria)
        .where(ProductoCategoria.producto_id == producto_id)
        .where(ProductoCategoria.es_principal == True)
    )
    current = session.exec(statement).first()
    if current:
        current.es_principal = False
        session.add(current)
