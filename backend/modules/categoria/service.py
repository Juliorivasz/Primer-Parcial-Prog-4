"""
Servicio de Categoría — lógica de negocio separada del router.
"""
from datetime import datetime
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from modules.categoria.model import Categoria
from modules.categoria.schema import CategoriaCreate, CategoriaUpdate


def get_all(
    session: Session,
    offset: int = 0,
    limit: int = 10,
    nombre: Optional[str] = None,
    include_inactivos: bool = False,
) -> List[Categoria]:
    """Lista categorías con paginación y filtro opcional por nombre."""
    statement = select(Categoria)

    if not include_inactivos:
        statement = statement.where(Categoria.deleted_at == None)

    if nombre:
        statement = statement.where(Categoria.nombre.icontains(nombre))

    statement = statement.offset(offset).limit(limit)
    return list(session.exec(statement).all())


def get_by_id(session: Session, categoria_id: int) -> Categoria:
    """
    Obtiene una categoría por ID.
    Lanza HTTPException 404 si no existe o está dada de baja.
    """
    categoria = session.get(Categoria, categoria_id)
    if not categoria or categoria.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Categoría con id {categoria_id} no encontrada.",
        )
    return categoria


def get_by_id_with_productos(session: Session, categoria_id: int) -> dict:
    """
    Obtiene una categoría con los productos vinculados vía ProductoCategoria.
    """
    from modules.producto_categoria.model import ProductoCategoria
    from modules.producto.model import Producto
    from modules.categoria.schema import ProductoEnCategoriaRead

    categoria = get_by_id(session, categoria_id)

    # Obtener productos vinculados a esta categoría
    statement = (
        select(ProductoCategoria, Producto)
        .where(ProductoCategoria.categoria_id == categoria_id)
        .join(Producto, ProductoCategoria.producto_id == Producto.id)
        .where(Producto.deleted_at == None)
    )
    results = session.exec(statement).all()
    productos_vinculados = [
        ProductoEnCategoriaRead(
            id=prod.id,
            nombre=prod.nombre,
            precio_base=prod.precio_base,
            disponible=prod.disponible,
        )
        for _, prod in results
    ]

    return {
        "id": categoria.id,
        "nombre": categoria.nombre,
        "descripcion": categoria.descripcion,
        "imagen_url": categoria.imagen_url,
        "parent_id": categoria.parent_id,
        "created_at": categoria.created_at,
        "updated_at": categoria.updated_at,
        "deleted_at": categoria.deleted_at,
        "productos_vinculados": productos_vinculados,
    }


def create(session: Session, data: CategoriaCreate) -> Categoria:
    """Crea y persiste una nueva categoría."""
    categoria = Categoria.model_validate(data)
    session.add(categoria)
    session.commit()
    session.refresh(categoria)
    return categoria


def update(session: Session, categoria_id: int, data: CategoriaUpdate) -> Categoria:
    """Actualización parcial (PATCH): solo modifica los campos enviados."""
    categoria = get_by_id(session, categoria_id)
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(categoria, key, value)
    categoria.updated_at = datetime.utcnow()
    session.add(categoria)
    session.commit()
    session.refresh(categoria)
    return categoria


def toggle_estado(session: Session, categoria_id: int) -> Categoria:
    """
    Alterna el estado de una categoría.
    Si está activa (deleted_at == None) → la da de baja.
    Si está inactiva (deleted_at != None) → la reactiva.
    """
    categoria = session.get(Categoria, categoria_id)
    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Categoría con id {categoria_id} no encontrada.",
        )

    if categoria.deleted_at is None:
        categoria.deleted_at = datetime.utcnow()
    else:
        categoria.deleted_at = None

    categoria.updated_at = datetime.utcnow()
    session.add(categoria)
    session.commit()
    session.refresh(categoria)
    return categoria
