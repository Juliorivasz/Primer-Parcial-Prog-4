import api from '../api/axios';
import type { 
  Producto, 
  ProductoCreate, 
  ProductoUpdate, 
  ProductoDetalle,
  ProductoIngredienteCreate,
  ProductoIngredienteUpdate,
  ProductoCategoriaCreate
} from '../types';

export const getProductos = async (nombre?: string, disponible?: boolean, include_inactivos?: boolean): Promise<Producto[]> => {
  const params: any = {};
  if (nombre) params.nombre = nombre;
  if (disponible !== undefined) params.disponible = disponible;
  if (include_inactivos) params.include_inactivos = true;
  return api.get('/productos/', { params });
};

export const getProducto = async (id: number): Promise<ProductoDetalle> => {
  return api.get(`/productos/${id}`);
};

export const createProducto = async (data: ProductoCreate): Promise<Producto> => {
  return api.post('/productos/', data);
};

export const updateProducto = async ({ id, data }: { id: number; data: ProductoUpdate }): Promise<Producto> => {
  return api.patch(`/productos/${id}`, data);
};

export const toggleEstadoProducto = async (id: number): Promise<Producto> => {
  return api.patch(`/productos/${id}/toggle-estado`);
};

// --- Relaciones: Producto-Ingrediente ---
export const addIngredienteToProducto = async ({ productoId, data }: { productoId: number; data: ProductoIngredienteCreate }) => {
  return api.post(`/productos/${productoId}/ingredientes/`, data);
};

export const updateIngredienteInProducto = async ({ 
  productoId, 
  ingredienteId, 
  data 
}: { 
  productoId: number; 
  ingredienteId: number; 
  data: ProductoIngredienteUpdate 
}) => {
  return api.patch(`/productos/${productoId}/ingredientes/${ingredienteId}`, data);
};

export const removeIngredienteFromProducto = async ({ productoId, ingredienteId }: { productoId: number; ingredienteId: number }) => {
  return api.delete(`/productos/${productoId}/ingredientes/${ingredienteId}`);
};

// --- Relaciones: Producto-Categoria ---
export const addCategoriaToProducto = async ({ productoId, data }: { productoId: number; data: ProductoCategoriaCreate }) => {
  return api.post(`/productos/${productoId}/categorias/`, data);
};

export const setCategoriaAsPrincipal = async ({ productoId, categoriaId }: { productoId: number; categoriaId: number }) => {
  return api.patch(`/productos/${productoId}/categorias/${categoriaId}/set-principal`);
};

export const removeCategoriaFromProducto = async ({ productoId, categoriaId }: { productoId: number; categoriaId: number }) => {
  return api.delete(`/productos/${productoId}/categorias/${categoriaId}`);
};
