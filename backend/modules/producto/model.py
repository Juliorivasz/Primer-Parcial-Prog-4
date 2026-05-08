"""
model.py  (compatibilidad)

Este archivo actúa como punto de entrada para mantener compatibilidad
con todos los imports existentes del estilo:

    from modules.producto.model import Producto, ProductoCategoria, ProductoIngrediente

Internamente, cada clase vive en su propio archivo dentro de models/:
    - models/producto.py
    - models/producto_categoria.py
    - models/producto_ingrediente.py
"""
from modules.producto.models import Producto, ProductoCategoria, ProductoIngrediente

__all__ = ["Producto", "ProductoCategoria", "ProductoIngrediente"]
