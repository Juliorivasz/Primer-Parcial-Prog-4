"""
Servicio de Ingrediente.
Sin soft delete — esta entidad no tiene deleted_at.
"""
from datetime import datetime
from typing import List, Optional
from fastapi import HTTPException, status
from sqlmodel import Session, select

from modules.ingrediente.model import Ingrediente
from modules.ingrediente.schema import IngredienteCreate, IngredienteUpdate


def get_all(
    session: Session,
    offset: int = 0,
    limit: int = 10,
    nombre: Optional[str] = None,
) -> List[Ingrediente]:
    statement = select(Ingrediente)
    if nombre:
        statement = statement.where(Ingrediente.nombre.icontains(nombre))
    statement = statement.offset(offset).limit(limit)
    return list(session.exec(statement).all())


def get_by_id(session: Session, ingrediente_id: int) -> Ingrediente:
    ingrediente = session.get(Ingrediente, ingrediente_id)
    if not ingrediente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ingrediente con id {ingrediente_id} no encontrado.",
        )
    return ingrediente


def create(session: Session, data: IngredienteCreate) -> Ingrediente:
    ingrediente = Ingrediente.model_validate(data)
    session.add(ingrediente)
    session.commit()
    session.refresh(ingrediente)
    return ingrediente


def update(
    session: Session, ingrediente_id: int, data: IngredienteUpdate
) -> Ingrediente:
    ingrediente = get_by_id(session, ingrediente_id)
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(ingrediente, key, value)
    ingrediente.updated_at = datetime.utcnow()
    session.add(ingrediente)
    session.commit()
    session.refresh(ingrediente)
    return ingrediente
