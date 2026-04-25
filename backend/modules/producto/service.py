"""
Servicio de Producto.

Incluye la lógica de la vista detallada con relaciones
(categorías vía ProductoCategoria, ingredientes vía ProductoIngrediente).
"""
from datetime import datetime
from typing import List, Optional
from fastapi import HTTPException, status
from sqlmodel import Session, select

from modules.producto.model import Producto
from modules.producto.schema import (
    CategoriaEnProductoRead,
    IngredienteDetalleRead,
    ProductoCreate,
    ProductoReadWithRelaciones,
    ProductoUpdate,
)
from modules.producto_categoria.model import ProductoCategoria
from modules.producto_ingrediente.model import ProductoIngrediente
from modules.categoria.model import Categoria
from modules.ingrediente.model import Ingrediente


def get_all(
    session: Session,
    offset: int = 0,
    limit: int = 10,
    nombre: Optional[str] = None,
    disponible: Optional[bool] = None,
    include_inactivos: bool = False,
) -> List[Producto]:
    statement = select(Producto)
    if not include_inactivos:
        statement = statement.where(Producto.deleted_at == None)
    if nombre:
        statement = statement.where(Producto.nombre.icontains(nombre))
    if disponible is not None:
        statement = statement.where(Producto.disponible == disponible)
    statement = statement.offset(offset).limit(limit)
    return list(session.exec(statement).all())


def get_by_id(session: Session, producto_id: int) -> Producto:
    producto = session.get(Producto, producto_id)
    if not producto or producto.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con id {producto_id} no encontrado.",
        )
    return producto


def get_by_id_with_relaciones(
    session: Session, producto_id: int
) -> ProductoReadWithRelaciones:
    """
    Vista detallada: trae producto con categorías (vía ProductoCategoria)
    e ingredientes (vía ProductoIngrediente) usando JOINs explícitos.
    """
    producto = get_by_id(session, producto_id)

    # JOIN ProductoCategoria + Categoria para obtener nombres y es_principal
    stmt_cat = (
        select(ProductoCategoria, Categoria)
        .where(ProductoCategoria.producto_id == producto_id)
        .join(Categoria, ProductoCategoria.categoria_id == Categoria.id)
    )
    cat_results = session.exec(stmt_cat).all()
    categorias = [
        CategoriaEnProductoRead(
            id=cat.id,
            nombre=cat.nombre,
            es_principal=pc.es_principal,
        )
        for pc, cat in cat_results
    ]

    # JOIN ProductoIngrediente + Ingrediente para obtener nombres y flags
    stmt_ing = (
        select(ProductoIngrediente, Ingrediente)
        .where(ProductoIngrediente.producto_id == producto_id)
        .join(Ingrediente, ProductoIngrediente.ingrediente_id == Ingrediente.id)
    )
    ing_results = session.exec(stmt_ing).all()
    ingredientes = [
        IngredienteDetalleRead(
            ingrediente_id=pi.ingrediente_id,
            nombre=ing.nombre,
            es_removible=pi.es_removible,
            es_alergeno=ing.es_alergeno,
        )
        for pi, ing in ing_results
    ]

    return ProductoReadWithRelaciones(
        id=producto.id,
        nombre=producto.nombre,
        descripcion=producto.descripcion,
        precio_base=producto.precio_base,
        imagen_url=producto.imagen_url,
        stock_cantidad=producto.stock_cantidad,
        disponible=producto.disponible,
        created_at=producto.created_at,
        updated_at=producto.updated_at,
        deleted_at=producto.deleted_at,
        categorias=categorias,
        ingredientes=ingredientes,
    )


def create(session: Session, data: ProductoCreate) -> Producto:
    producto = Producto.model_validate(data)
    session.add(producto)
    session.commit()
    session.refresh(producto)
    return producto


def update(
    session: Session, producto_id: int, data: ProductoUpdate
) -> Producto:
    producto = get_by_id(session, producto_id)
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(producto, key, value)
    producto.updated_at = datetime.utcnow()
    session.add(producto)
    session.commit()
    session.refresh(producto)
    return producto


def toggle_estado(session: Session, producto_id: int) -> Producto:
    """
    Alterna el estado de un producto.
    Si está activo (deleted_at == None) → lo da de baja y marca no disponible.
    Si está inactivo (deleted_at != None) → lo reactiva y marca disponible.
    """
    producto = session.get(Producto, producto_id)
    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con id {producto_id} no encontrado.",
        )

    if producto.deleted_at is None:
        producto.deleted_at = datetime.utcnow()
        producto.disponible = False
    else:
        producto.deleted_at = None
        producto.disponible = True

    producto.updated_at = datetime.utcnow()
    session.add(producto)
    session.commit()
    session.refresh(producto)
    return producto
