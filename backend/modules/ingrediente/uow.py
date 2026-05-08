from sqlmodel import Session
from core.uow import BaseUnitOfWork
from modules.ingrediente.repository import IngredienteRepository

class IngredienteUnitOfWork(BaseUnitOfWork):
    def __init__(self, session: Session):
        super().__init__(session)
        self.ingredientes = IngredienteRepository(session)
