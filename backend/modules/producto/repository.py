from typing import List, Optional, Tuple
from sqlmodel import select, Session
from core.repository import BaseRepository
from modules.producto.model import Producto, ProductoCategoria, ProductoIngrediente
from modules.categoria.model import Categoria
from modules.ingrediente.model import Ingrediente

class ProductoRepository(BaseRepository[Producto]):
    def __init__(self, session: Session):
        super().__init__(session, Producto)

    def get_all_filtered(self, offset: int, limit: int, nombre: Optional[str], disponible: Optional[bool], include_inactivos: bool) -> List[Producto]:
        statement = select(Producto)
        if not include_inactivos:
            statement = statement.where(Producto.deleted_at == None)
        if nombre:
            statement = statement.where(Producto.nombre.icontains(nombre))
        if disponible is not None:
            statement = statement.where(Producto.disponible == disponible)
        statement = statement.offset(offset).limit(limit)
        return list(self.session.exec(statement).all())

    def get_categorias_of_producto(self, producto_id: int) -> List[Tuple[ProductoCategoria, Categoria]]:
        stmt = (
            select(ProductoCategoria, Categoria)
            .where(ProductoCategoria.producto_id == producto_id)
            .join(Categoria, ProductoCategoria.categoria_id == Categoria.id)
        )
        return list(self.session.exec(stmt).all())

    def get_ingredientes_of_producto(self, producto_id: int) -> List[Tuple[ProductoIngrediente, Ingrediente]]:
        stmt = (
            select(ProductoIngrediente, Ingrediente)
            .where(ProductoIngrediente.producto_id == producto_id)
            .join(Ingrediente, ProductoIngrediente.ingrediente_id == Ingrediente.id)
        )
        return list(self.session.exec(stmt).all())

    # Métodos para manejar relaciones (crear/borrar)
    def clear_categorias(self, producto_id: int):
        stmt = select(ProductoCategoria).where(ProductoCategoria.producto_id == producto_id)
        for pc in self.session.exec(stmt).all():
            self.session.delete(pc)

    def clear_ingredientes(self, producto_id: int):
        stmt = select(ProductoIngrediente).where(ProductoIngrediente.producto_id == producto_id)
        for pi in self.session.exec(stmt).all():
            self.session.delete(pi)

    def add_categoria(self, producto_id: int, categoria_id: int, es_principal: bool):
        pc = ProductoCategoria(producto_id=producto_id, categoria_id=categoria_id, es_principal=es_principal)
        self.session.add(pc)

    def add_ingrediente(self, producto_id: int, ingrediente_id: int, es_removible: bool):
        pi = ProductoIngrediente(producto_id=producto_id, ingrediente_id=ingrediente_id, es_removible=es_removible)
        self.session.add(pi)
