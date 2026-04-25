import sys
import os

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlmodel import SQLModel
from database import engine

# Importar modelos para que SQLModel los registre
from modules.categoria.model import Categoria
from modules.ingrediente.model import Ingrediente
from modules.producto.model import Producto
from modules.producto_categoria.model import ProductoCategoria
from modules.producto_ingrediente.model import ProductoIngrediente

def reset_database():
    print("Iniciando purgado de la base de datos (Drop All)...")
    SQLModel.metadata.drop_all(engine)
    print("Recreando las tablas con la nueva estructura (Create All)...")
    SQLModel.metadata.create_all(engine)
    print("¡Base de datos recreada exitosamente!")

if __name__ == "__main__":
    reset_database()
