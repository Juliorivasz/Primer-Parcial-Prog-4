from sqlmodel import Session
from core.uow import BaseUnitOfWork
from modules.categoria.repository import CategoriaRepository

class CategoriaUnitOfWork(BaseUnitOfWork):
    def __init__(self, session: Session):
        super().__init__(session)
        self.categorias = CategoriaRepository(session)
