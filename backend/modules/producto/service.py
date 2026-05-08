"""
Servicio de Producto.

Toda operación que modifica datos se ejecuta dentro de un bloque `with uow:`
garantizando atomicidad: si cualquier paso falla, el UnitOfWork hace rollback
automático y ninguna modificación parcial queda guardada en la base de datos.

Flujo de create/update:
  1. Validar existencia del producto (update).
  2. Persistir campos base del producto (flush — obtiene ID sin commitear).
  3. Limpiar relaciones previas (update) y agregar las nuevas.
  4. uow.commit() — un único commit final confirma TODO en una transacción.
"""
from typing import List, Optional
from fastapi import HTTPException, status
from datetime import datetime

from modules.producto.model import Producto
from modules.producto.schema import (
    CategoriaEnProductoRead,
    IngredienteDetalleRead,
    ProductoCreate,
    ProductoReadWithRelaciones,
    ProductoUpdate,
)
from modules.producto.uow import ProductoUnitOfWork


# ---------------------------------------------------------------------------
# Lectura
# ---------------------------------------------------------------------------

def get_all(
    uow: ProductoUnitOfWork,
    offset: int = 0,
    limit: int = 10,
    nombre: Optional[str] = None,
    disponible: Optional[bool] = None,
    include_inactivos: bool = False,
) -> List[Producto]:
    return uow.productos.get_all_filtered(offset, limit, nombre, disponible, include_inactivos)


def get_by_id(uow: ProductoUnitOfWork, producto_id: int) -> Producto:
    producto = uow.productos.get(producto_id)
    if not producto or producto.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con id {producto_id} no encontrado.",
        )
    return producto


def get_by_id_with_relaciones(uow: ProductoUnitOfWork, producto_id: int) -> ProductoReadWithRelaciones:
    producto = get_by_id(uow, producto_id)

    cat_results = uow.productos.get_categorias_of_producto(producto_id)
    categorias = [
        CategoriaEnProductoRead(id=cat.id, nombre=cat.nombre, es_principal=pc.es_principal)
        for pc, cat in cat_results
    ]

    ing_results = uow.productos.get_ingredientes_of_producto(producto_id)
    ingredientes = [
        IngredienteDetalleRead(
            ingrediente_id=pi.ingrediente_id,
            nombre=ing.nombre,
            es_removible=pi.es_removible,
            es_alergeno=ing.es_alergeno,
        )
        for pi, ing in ing_results
    ]

    return ProductoReadWithRelaciones(
        id=producto.id,
        nombre=producto.nombre,
        descripcion=producto.descripcion,
        precio_base=producto.precio_base,
        imagen_url=producto.imagen_url,
        stock_cantidad=producto.stock_cantidad,
        disponible=producto.disponible,
        created_at=producto.created_at,
        updated_at=producto.updated_at,
        deleted_at=producto.deleted_at,
        categorias=categorias,
        ingredientes=ingredientes,
    )


# ---------------------------------------------------------------------------
# Escritura — atomicidad garantizada por UnitOfWork
# ---------------------------------------------------------------------------

def create(uow: ProductoUnitOfWork, data: ProductoCreate) -> ProductoReadWithRelaciones:
    """
    Crea un producto con sus relaciones en una sola transacción atómica.

    Pasos dentro del bloque `with uow`:
      1. Crear el producto base → flush() obtiene el ID sin commitear.
      2. Insertar filas en producto_categoria y producto_ingrediente.
      3. uow.commit() confirma todo junto. Si algo falla → rollback automático.
    """
    with uow:
        # 1. Producto base
        producto_data = data.model_dump(exclude={"categorias", "ingredientes"}, exclude_unset=True)
        producto = Producto(**producto_data)
        uow.productos.create(producto)  # flush interno → genera producto.id

        # 2. Relaciones
        for cat in (data.categorias or []):
            uow.productos.add_categoria(producto.id, cat.categoria_id, cat.es_principal)

        for ing in (data.ingredientes or []):
            uow.productos.add_ingrediente(producto.id, ing.ingrediente_id, ing.es_removible)

        # El commit automático se realiza al salir del bloque `with uow`

    # Lectura post-commit (sesión activa del contexto get_session)
    return get_by_id_with_relaciones(uow, producto.id)


def update(uow: ProductoUnitOfWork, producto_id: int, data: ProductoUpdate) -> ProductoReadWithRelaciones:
    """
    Actualiza un producto y sus relaciones en una sola transacción atómica.

    Estrategia para relaciones: DELETE + INSERT completo (replace).
    Esto garantiza que el estado final es exactamente el que el cliente envió,
    sin necesidad de calcular diffs. Si la lista viene como `null` (no incluida
    en el payload), las relaciones existentes se dejan intactas.
    """
    with uow:
        # 1. Verificar existencia
        producto = get_by_id(uow, producto_id)

        # 2. Actualizar campos base del producto
        update_data = data.model_dump(exclude={"categorias", "ingredientes"}, exclude_unset=True)
        if update_data:
            update_data["updated_at"] = datetime.utcnow()
            uow.productos.update(producto, update_data)

        # 3. Reemplazar categorías si el payload las incluye
        if data.categorias is not None:
            uow.productos.clear_categorias(producto_id)
            for cat in data.categorias:
                uow.productos.add_categoria(producto.id, cat.categoria_id, cat.es_principal)

        # 4. Reemplazar ingredientes si el payload los incluye
        if data.ingredientes is not None:
            uow.productos.clear_ingredientes(producto_id)
            for ing in data.ingredientes:
                uow.productos.add_ingrediente(producto.id, ing.ingrediente_id, ing.es_removible)

        # El commit automático se realiza al salir del bloque `with uow`

    return get_by_id_with_relaciones(uow, producto_id)


def toggle_estado(uow: ProductoUnitOfWork, producto_id: int) -> Producto:
    """
    Activa o desactiva (soft-delete) un producto en una transacción atómica.
    """
    with uow:
        producto = uow.productos.toggle_status(producto_id)
    return producto
