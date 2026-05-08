from typing import List, Optional
from sqlmodel import select, Session
from core.repository import BaseRepository
from modules.categoria.model import Categoria

class CategoriaRepository(BaseRepository[Categoria]):
    def __init__(self, session: Session):
        super().__init__(session, Categoria)

    def get_all_filtered(self, offset: int, limit: int, nombre: Optional[str], activa: Optional[bool], include_inactivos: bool) -> List[Categoria]:
        statement = select(Categoria)
        if not include_inactivos:
            statement = statement.where(Categoria.deleted_at == None)
        if nombre:
            statement = statement.where(Categoria.nombre.icontains(nombre))
        if activa is not None:
            statement = statement.where(Categoria.activa == activa)
        statement = statement.offset(offset).limit(limit)
        return list(self.session.exec(statement).all())
