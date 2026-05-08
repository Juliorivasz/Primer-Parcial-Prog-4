"""
Router de Producto.
"""
from typing import Annotated, List, Optional
from fastapi import APIRouter, Depends, Path, Query, status
from sqlmodel import Session

from database import get_session
from modules.producto import service
from modules.producto.uow import ProductoUnitOfWork
from modules.producto.schema import (
    ProductoCreate,
    ProductoRead,
    ProductoReadWithRelaciones,
    ProductoUpdate,
)

router = APIRouter(prefix="/productos", tags=["Productos"])

def get_uow(session: Session = Depends(get_session)) -> ProductoUnitOfWork:
    return ProductoUnitOfWork(session)

UoWDep = Annotated[ProductoUnitOfWork, Depends(get_uow)]


@router.get("/", response_model=List[ProductoRead])
def list_productos(
    uow: UoWDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    nombre: Annotated[Optional[str], Query(max_length=200)] = None,
    disponible: Annotated[Optional[bool], Query(description="Filtrar por disponibilidad")] = None,
    include_inactivos: Annotated[
        bool, Query(description="Incluir registros dados de baja")
    ] = False,
):
    """Lista productos con paginación y filtros opcionales."""
    return service.get_all(uow, offset, limit, nombre, disponible, include_inactivos)


@router.get("/{producto_id}", response_model=ProductoReadWithRelaciones)
def get_producto(
    uow: UoWDep,
    producto_id: Annotated[int, Path(ge=1)],
):
    """Obtiene un producto con todas sus relaciones."""
    return service.get_by_id_with_relaciones(uow, producto_id)


@router.post("/", response_model=ProductoRead, status_code=status.HTTP_201_CREATED)
def create_producto(uow: UoWDep, data: ProductoCreate):
    """Crea un nuevo producto."""
    return service.create(uow, data)


@router.patch("/{producto_id}", response_model=ProductoRead)
def update_producto(
    uow: UoWDep,
    producto_id: Annotated[int, Path(ge=1)],
    data: ProductoUpdate,
):
    """Actualiza parcialmente un producto."""
    return service.update(uow, producto_id, data)


@router.patch("/{producto_id}/toggle-estado", response_model=ProductoRead)
def toggle_estado_producto(
    uow: UoWDep,
    producto_id: Annotated[int, Path(ge=1)],
):
    """Alterna el estado activo/inactivo de un producto."""
    return service.toggle_estado(uow, producto_id)
