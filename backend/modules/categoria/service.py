from datetime import datetime
from typing import List, Optional
from fastapi import HTTPException, status
from sqlmodel import select

from modules.categoria.model import Categoria
from modules.categoria.schema import CategoriaCreate, CategoriaUpdate, ProductoEnCategoriaRead
from modules.categoria.uow import CategoriaUnitOfWork
from modules.producto.model import ProductoCategoria, Producto


def get_all(
    uow: CategoriaUnitOfWork,
    offset: int = 0,
    limit: int = 10,
    nombre: Optional[str] = None,
    include_inactivos: bool = False,
) -> List[Categoria]:
    return uow.categorias.get_all_filtered(offset, limit, nombre, None, include_inactivos)


def get_by_id(uow: CategoriaUnitOfWork, categoria_id: int) -> Categoria:
    categoria = uow.categorias.get(categoria_id)
    if not categoria or categoria.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Categoría con id {categoria_id} no encontrada.",
        )
    return categoria


def get_by_id_with_productos(uow: CategoriaUnitOfWork, categoria_id: int) -> dict:
    categoria = get_by_id(uow, categoria_id)

    statement = (
        select(ProductoCategoria, Producto)
        .where(ProductoCategoria.categoria_id == categoria_id)
        .join(Producto, ProductoCategoria.producto_id == Producto.id)
        .where(Producto.deleted_at == None)
    )
    results = uow.session.exec(statement).all()
    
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


def create(uow: CategoriaUnitOfWork, data: CategoriaCreate) -> Categoria:
    with uow:
        categoria = Categoria.model_validate(data)
        uow.categorias.create(categoria)
        uow.session.flush() # Forzar generacion de ID
        uow.session.refresh(categoria)
        return categoria


def update(uow: CategoriaUnitOfWork, categoria_id: int, data: CategoriaUpdate) -> Categoria:
    with uow:
        categoria = get_by_id(uow, categoria_id)
        update_data = data.model_dump(exclude_unset=True)
        uow.categorias.update(categoria, update_data)
        uow.session.flush()
        uow.session.refresh(categoria)
        return categoria


def toggle_estado(uow: CategoriaUnitOfWork, categoria_id: int) -> Categoria:
    with uow:
        categoria = uow.categorias.toggle_status(categoria_id)
        uow.session.flush()
        uow.session.refresh(categoria)
        return categoria
