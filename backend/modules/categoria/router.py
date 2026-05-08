"""
Router de Categoría — define todos los endpoints HTTP.
"""
from typing import Annotated, List, Optional
from fastapi import APIRouter, Depends, Path, Query, status
from sqlmodel import Session

from database import get_session
from modules.categoria import service
from modules.categoria.uow import CategoriaUnitOfWork
from modules.categoria.schema import (
    CategoriaCreate,
    CategoriaRead,
    CategoriaReadWithProductos,
    CategoriaUpdate,
)

router = APIRouter(prefix="/categorias", tags=["Categorías"])

def get_uow(session: Session = Depends(get_session)) -> CategoriaUnitOfWork:
    return CategoriaUnitOfWork(session)

UoWDep = Annotated[CategoriaUnitOfWork, Depends(get_uow)]


@router.get("/", response_model=List[CategoriaRead])
def list_categorias(
    uow: UoWDep,
    offset: Annotated[int, Query(ge=0, description="Registros a saltar")] = 0,
    limit: Annotated[int, Query(ge=1, le=100, description="Máximo de resultados")] = 10,
    nombre: Annotated[
        Optional[str], Query(max_length=100, description="Filtrar por nombre (parcial)")
    ] = None,
    include_inactivos: Annotated[
        bool, Query(description="Incluir registros dados de baja")
    ] = False,
):
    """Lista categorías con paginación y filtro por nombre."""
    return service.get_all(uow, offset, limit, nombre, include_inactivos)


@router.get("/{categoria_id}", response_model=CategoriaReadWithProductos)
def get_categoria(
    uow: UoWDep,
    categoria_id: Annotated[int, Path(ge=1, description="ID de la categoría")],
):
    """Obtiene una categoría con todos sus productos vinculados."""
    return service.get_by_id_with_productos(uow, categoria_id)


@router.post("/", response_model=CategoriaRead, status_code=status.HTTP_201_CREATED)
def create_categoria(uow: UoWDep, data: CategoriaCreate):
    """Crea una nueva categoría. Retorna 201 con el objeto creado."""
    return service.create(uow, data)


@router.patch("/{categoria_id}", response_model=CategoriaRead)
def update_categoria(
    uow: UoWDep,
    categoria_id: Annotated[int, Path(ge=1)],
    data: CategoriaUpdate,
):
    """Actualiza parcialmente una categoría (solo los campos enviados)."""
    return service.update(uow, categoria_id, data)


@router.patch("/{categoria_id}/toggle-estado", response_model=CategoriaRead)
def toggle_estado_categoria(
    uow: UoWDep,
    categoria_id: Annotated[int, Path(ge=1)],
):
    """Alterna el estado activo/inactivo de una categoría."""
    return service.toggle_estado(uow, categoria_id)
