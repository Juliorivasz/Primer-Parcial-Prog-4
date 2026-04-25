import os
from sqlmodel import SQLModel, Session, create_engine
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/foodstoredb")
DEBUG = os.getenv("DEBUG", "False") == "True"

# echo=True muestra las queries SQL en la terminal (activo solo si DEBUG=True)
engine = create_engine(DATABASE_URL, echo=DEBUG)


def create_db_and_tables():
    """
    Importa todos los modelos para que SQLModel los registre
    y luego crea las tablas en la base de datos si no existen.
    """
    from modules.categoria.model import Categoria  # noqa: F401
    from modules.ingrediente.model import Ingrediente  # noqa: F401
    from modules.producto.model import Producto  # noqa: F401
    from modules.producto_ingrediente.model import ProductoIngrediente  # noqa: F401
    from modules.producto_categoria.model import ProductoCategoria  # noqa: F401

    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
