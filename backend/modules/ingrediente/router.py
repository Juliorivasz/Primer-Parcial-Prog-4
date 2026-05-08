"""
Router de Ingrediente.
Sin endpoint de toggle-estado (esta entidad no tiene soft delete).
"""
from typing import Annotated, List, Optional
from fastapi import APIRouter, Depends, Path, Query, status
from sqlmodel import Session

from database import get_session
from modules.ingrediente import service
from modules.ingrediente.uow import IngredienteUnitOfWork
from modules.ingrediente.schema import (
    IngredienteCreate,
    IngredienteRead,
    IngredienteUpdate,
)

router = APIRouter(prefix="/ingredientes", tags=["Ingredientes"])

def get_uow(session: Session = Depends(get_session)) -> IngredienteUnitOfWork:
    return IngredienteUnitOfWork(session)

UoWDep = Annotated[IngredienteUnitOfWork, Depends(get_uow)]


@router.get("/", response_model=List[IngredienteRead])
def list_ingredientes(
    uow: UoWDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    nombre: Annotated[Optional[str], Query(max_length=100)] = None,
):
    """Lista ingredientes con paginación y filtro por nombre."""
    return service.get_all(uow, offset, limit, nombre)


@router.get("/{ingrediente_id}", response_model=IngredienteRead)
def get_ingrediente(
    uow: UoWDep,
    ingrediente_id: Annotated[int, Path(ge=1)],
):
    """Obtiene un ingrediente por ID."""
    return service.get_by_id(uow, ingrediente_id)


@router.post("/", response_model=IngredienteRead, status_code=status.HTTP_201_CREATED)
def create_ingrediente(uow: UoWDep, data: IngredienteCreate):
    """Crea un nuevo ingrediente."""
    return service.create(uow, data)


@router.patch("/{ingrediente_id}", response_model=IngredienteRead)
def update_ingrediente(
    uow: UoWDep,
    ingrediente_id: Annotated[int, Path(ge=1)],
    data: IngredienteUpdate,
):
    """Actualiza parcialmente un ingrediente."""
    return service.update(uow, ingrediente_id, data)
