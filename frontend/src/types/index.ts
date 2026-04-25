// ==========================================
// Tipos base y utilidades
// ==========================================
export type PaginatedResponse<T> = T[];

// ==========================================
// Categoría
// ==========================================
export interface CategoriaBase {
  nombre: string;
  descripcion?: string | null;
  imagen_url?: string | null;
  parent_id?: number | null;
}

export interface Categoria extends CategoriaBase {
  id: number;
  created_at?: string | null;
  updated_at?: string | null;
  deleted_at?: string | null;
}

export interface CategoriaCreate extends CategoriaBase {}
export interface CategoriaUpdate extends Partial<CategoriaBase> {}

export interface ProductoEnCategoria {
  id: number;
  nombre: string;
  precio_base: number;
  disponible: boolean;
}

export interface CategoriaDetalle extends Categoria {
  productos_vinculados: ProductoEnCategoria[];
}

// ==========================================
// Ingrediente (sin soft delete)
// ==========================================
export interface IngredienteBase {
  nombre: string;
  descripcion?: string | null;
  es_alergeno: boolean;
}

export interface Ingrediente extends IngredienteBase {
  id: number;
  created_at?: string | null;
  updated_at?: string | null;
}

export interface IngredienteCreate extends IngredienteBase {}
export interface IngredienteUpdate extends Partial<IngredienteBase> {}

// ==========================================
// Producto
// ==========================================
export interface ProductoBase {
  nombre: string;
  descripcion?: string | null;
  precio_base: number;
  imagen_url?: string | null;
  stock_cantidad: number;
  disponible: boolean;
}

export interface Producto extends ProductoBase {
  id: number;
  created_at?: string | null;
  updated_at?: string | null;
  deleted_at?: string | null;
}

export interface ProductoCreate extends ProductoBase {}
export interface ProductoUpdate extends Partial<ProductoBase> {}

// ==========================================
// Relaciones Anidadas para Producto Detalle
// ==========================================
export interface CategoriaEnProducto {
  id: number;
  nombre: string;
  es_principal: boolean;
}

export interface IngredienteDetalle {
  ingrediente_id: number;
  nombre: string;
  es_removible: boolean;
  es_alergeno: boolean;
}

export interface ProductoDetalle extends Producto {
  categorias: CategoriaEnProducto[];
  ingredientes: IngredienteDetalle[];
}

// ==========================================
// ProductoIngrediente (Tabla Intermedia)
// ==========================================
export interface ProductoIngredienteCreate {
  ingrediente_id: number;
  es_removible: boolean;
}

export interface ProductoIngredienteUpdate {
  es_removible?: boolean;
}

export interface ProductoIngrediente {
  producto_id: number;
  ingrediente_id: number;
  es_removible: boolean;
}

// ==========================================
// ProductoCategoria (Tabla Intermedia)
// ==========================================
export interface ProductoCategoriaCreate {
  categoria_id: number;
  es_principal: boolean;
}

export interface ProductoCategoria {
  categoria_id: number;
  nombre: string;
  es_principal: boolean;
}
