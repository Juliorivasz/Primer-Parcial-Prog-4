from sqlmodel import Session

class BaseUnitOfWork:
    def __init__(self, session: Session):
        self.session = session

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.rollback()
            return False  # Permite que la excepción original se propague

        try:
            self.commit()
        except Exception:
            self.rollback()
            raise
        # No cerramos la sesión aquí porque la gestiona FastAPI (get_session)

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()
