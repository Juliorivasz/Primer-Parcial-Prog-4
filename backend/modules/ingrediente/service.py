from typing import List, Optional
from fastapi import HTTPException, status

from modules.ingrediente.model import Ingrediente
from modules.ingrediente.schema import IngredienteCreate, IngredienteUpdate
from modules.ingrediente.uow import IngredienteUnitOfWork


def get_all(
    uow: IngredienteUnitOfWork,
    offset: int = 0,
    limit: int = 10,
    nombre: Optional[str] = None,
) -> List[Ingrediente]:
    return uow.ingredientes.get_all_filtered(offset, limit, nombre)


def get_by_id(uow: IngredienteUnitOfWork, ingrediente_id: int) -> Ingrediente:
    ingrediente = uow.ingredientes.get(ingrediente_id)
    if not ingrediente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ingrediente con id {ingrediente_id} no encontrado.",
        )
    return ingrediente


def create(uow: IngredienteUnitOfWork, data: IngredienteCreate) -> Ingrediente:
    with uow:
        ingrediente = Ingrediente.model_validate(data)
        uow.ingredientes.create(ingrediente)
        uow.session.flush()
        uow.session.refresh(ingrediente)
        return ingrediente


def update(
    uow: IngredienteUnitOfWork, ingrediente_id: int, data: IngredienteUpdate
) -> Ingrediente:
    with uow:
        ingrediente = get_by_id(uow, ingrediente_id)
        update_data = data.model_dump(exclude_unset=True)
        uow.ingredientes.update(ingrediente, update_data)
        uow.session.flush()
        uow.session.refresh(ingrediente)
        return ingrediente
