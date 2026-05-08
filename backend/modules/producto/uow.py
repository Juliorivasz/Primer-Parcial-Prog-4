from sqlmodel import Session
from core.uow import BaseUnitOfWork
from modules.producto.repository import ProductoRepository

class ProductoUnitOfWork(BaseUnitOfWork):
    def __init__(self, session: Session):
        super().__init__(session)
        self.productos = ProductoRepository(session)
