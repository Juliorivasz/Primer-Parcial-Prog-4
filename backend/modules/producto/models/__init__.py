"""
models/__init__.py

Re-exporta todas las entidades del módulo producto en el orden correcto
de importación para que SQLAlchemy registre los mappers sin errores.

El orden importa:
  1. Tablas intermedias primero (dependen de producto e ingrediente/categoria
     solo via TYPE_CHECKING, no en runtime).
  2. Producto al final (referencia a las intermedias via string forward refs).

El resto del código sigue importando desde `modules.producto.model`
(el archivo model.py del módulo, que importa desde aquí).
"""
from modules.producto.models.producto_categoria import ProductoCategoria
from modules.producto.models.producto_ingrediente import ProductoIngrediente
from modules.producto.models.producto import Producto

__all__ = ["Producto", "ProductoCategoria", "ProductoIngrediente"]
