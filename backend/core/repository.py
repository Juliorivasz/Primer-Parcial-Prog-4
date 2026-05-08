from typing import TypeVar, Generic, Type, Any, Optional, List
from sqlmodel import SQLModel, Session, select
from fastapi import HTTPException, status
from datetime import datetime

ModelType = TypeVar("ModelType", bound=SQLModel)

class BaseRepository(Generic[ModelType]):
    def __init__(self, session: Session, model: Type[ModelType]):
        self.session = session
        self.model = model

    def get(self, id: Any) -> Optional[ModelType]:
        return self.session.get(self.model, id)

    def get_all(self) -> List[ModelType]:
        statement = select(self.model)
        return list(self.session.exec(statement).all())

    def create(self, obj_in: ModelType) -> ModelType:
        self.session.add(obj_in)
        # Flush para obtener el ID generado sin commitear la transacción
        self.session.flush()
        self.session.refresh(obj_in)
        return obj_in

    def update(self, db_obj: ModelType, obj_in: dict) -> ModelType:
        for key, value in obj_in.items():
            setattr(db_obj, key, value)
        if hasattr(db_obj, "updated_at"):
            db_obj.updated_at = datetime.utcnow()
        self.session.add(db_obj)
        self.session.flush()
        self.session.refresh(db_obj)
        return db_obj

    def delete(self, id: Any) -> ModelType:
        obj = self.get(id)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{self.model.__name__} con id {id} no encontrado.",
            )
        self.session.delete(obj)
        self.session.flush()
        return obj

    def toggle_status(self, id: Any) -> ModelType:
        """
        Cambia el estado de soft-delete del objeto.
        Solo hace session.add() — el commit/rollback lo controla el UnitOfWork.
        """
        obj = self.get(id)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{self.model.__name__} con id {id} no encontrado.",
            )

        if hasattr(obj, "deleted_at"):
            if obj.deleted_at is None:
                obj.deleted_at = datetime.utcnow()
                if hasattr(obj, "disponible"):
                    obj.disponible = False
            else:
                obj.deleted_at = None
                if hasattr(obj, "disponible"):
                    obj.disponible = True

            if hasattr(obj, "updated_at"):
                obj.updated_at = datetime.utcnow()

            self.session.add(obj)

        return obj
