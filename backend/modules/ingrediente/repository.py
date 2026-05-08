from typing import List, Optional
from sqlmodel import select, Session
from core.repository import BaseRepository
from modules.ingrediente.model import Ingrediente

class IngredienteRepository(BaseRepository[Ingrediente]):
    def __init__(self, session: Session):
        super().__init__(session, Ingrediente)

    def get_all_filtered(self, offset: int, limit: int, nombre: Optional[str], es_alergeno: Optional[bool] = None) -> List[Ingrediente]:
        statement = select(Ingrediente)
        if nombre:
            statement = statement.where(Ingrediente.nombre.icontains(nombre))
        if es_alergeno is not None:
            statement = statement.where(Ingrediente.es_alergeno == es_alergeno)
        statement = statement.offset(offset).limit(limit)
        return list(self.session.exec(statement).all())
