from database import get_session, engine
from sqlmodel import Session
from modules.ingrediente.schema import IngredienteCreate
from modules.ingrediente.uow import IngredienteUnitOfWork
from modules.ingrediente.service import create

def test_create():
    try:
        with Session(engine) as session:
            uow = IngredienteUnitOfWork(session)
            data = IngredienteCreate(nombre="Prueba", es_alergeno=False)
            res = create(uow, data)
            print("OK", res)
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_create()
