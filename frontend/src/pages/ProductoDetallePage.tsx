import React, { useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { 
  getProducto, 
  addIngredienteToProducto, 
  removeIngredienteFromProducto,
  addCategoriaToProducto,
  removeCategoriaFromProducto,
  setCategoriaAsPrincipal,
} from '../services/productoService';
import { getIngredientes } from '../services/ingredienteService';
import { getCategorias } from '../services/categoriaService';
import Modal from '../components/ui/Modal';
import Button from '../components/ui/Button';

const ProductoDetallePage = () => {
  const { id } = useParams<{ id: string }>();
  const queryClient = useQueryClient();
  const productoId = parseInt(id || '0');

  // Modales states
  const [modalIngrediente, setModalIngrediente] = useState(false);
  const [modalCategoria, setModalCategoria] = useState(false);

  // Form states
  const [nuevoIng, setNuevoIng] = useState({ ingrediente_id: 0, es_removible: false });
  const [nuevaCat, setNuevaCat] = useState({ categoria_id: 0, es_principal: false });

  // --- Queries ---
  const { data: producto, isLoading, isError } = useQuery({
    queryKey: ['producto', productoId],
    queryFn: () => getProducto(productoId),
    enabled: !!productoId
  });

  const { data: todosIngredientes } = useQuery({
    queryKey: ['ingredientes'],
    queryFn: () => getIngredientes()
  });

  const { data: todasCategorias } = useQuery({
    queryKey: ['categorias'],
    queryFn: () => getCategorias()
  });

  // --- Mutations ---
  const addIngMutation = useMutation({
    mutationFn: addIngredienteToProducto,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['producto', productoId] });
      setModalIngrediente(false);
      setNuevoIng({ ingrediente_id: 0, es_removible: false });
    }
  });

  const removeIngMutation = useMutation({
    mutationFn: removeIngredienteFromProducto,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['producto', productoId] })
  });

  const addCatMutation = useMutation({
    mutationFn: addCategoriaToProducto,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['producto', productoId] });
      setModalCategoria(false);
      setNuevaCat({ categoria_id: 0, es_principal: false });
    }
  });

  const removeCatMutation = useMutation({
    mutationFn: removeCategoriaFromProducto,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['producto', productoId] })
  });

  const setPrincipalMutation = useMutation({
    mutationFn: setCategoriaAsPrincipal,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['producto', productoId] })
  });

  // --- Handlers ---
  const handleAddIngrediente = (e: React.FormEvent) => {
    e.preventDefault();
    if (nuevoIng.ingrediente_id === 0) return;
    addIngMutation.mutate({ productoId, data: nuevoIng });
  };

  const handleAddCategoria = (e: React.FormEvent) => {
    e.preventDefault();
    if (nuevaCat.categoria_id === 0) return;
    addCatMutation.mutate({ productoId, data: nuevaCat });
  };

  // Encontrar categoría principal
  const categoriaPrincipal = producto?.categorias.find(c => c.es_principal);

  if (isLoading) return <div className="text-center py-20 animate-pulse text-xl text-primary font-semibold">Cargando...</div>;
  if (isError || !producto) return <div className="text-danger p-6 text-center">Error al cargar el producto.</div>;

  return (
    <div className="space-y-6">
      {/* Header Profile */}
      <div className="bg-surface rounded-2xl border border-border p-8 shadow-sm">
        <Link to="/productos" className="text-primary hover:text-primary-hover text-sm font-medium flex items-center gap-2 mb-6 w-fit">
          &larr; Volver a Productos
        </Link>
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-4xl font-bold text-text">{producto.nombre}</h1>
            <p className="text-text-muted mt-2 text-lg max-w-2xl">{producto.descripcion || 'Sin descripción'}</p>
            <div className="mt-6 flex items-center gap-4">
              <span className="text-3xl font-bold text-primary bg-primary/10 px-4 py-1.5 rounded-xl border border-primary/20">
                ${producto.precio_base.toFixed(2)}
              </span>
              <span className={`px-4 py-2 rounded-xl text-sm font-semibold border ${producto.disponible ? 'bg-success/10 text-success border-success/20' : 'bg-surface-2 text-text-muted border-border'}`}>
                {producto.disponible ? '🟢 Disponible' : '⚫ No Disponible'}
              </span>
              <span className="px-4 py-2 rounded-xl text-sm font-semibold border bg-surface-2 text-text-muted border-border">
                📦 Stock: {producto.stock_cantidad}
              </span>
            </div>
          </div>
          
          <div className="text-right">
            <span className="text-xs uppercase tracking-widest text-text-muted font-semibold">Categoría Principal</span>
            <p className="text-lg font-medium text-text mt-1">{categoriaPrincipal?.nombre || 'Ninguna'}</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Ingredientes (N:N con es_removible) */}
        <div className="bg-surface border border-border rounded-2xl overflow-hidden shadow-sm flex flex-col">
          <div className="p-6 border-b border-border flex justify-between items-center bg-surface-2/30">
            <div>
              <h2 className="text-xl font-bold bg-gradient-to-r from-primary to-orange-400 bg-clip-text text-transparent">Ingredientes</h2>
              <p className="text-text-muted text-sm">Composición del producto</p>
            </div>
            <Button size="sm" onClick={() => setModalIngrediente(true)} className="gap-2">
              + Añadir
            </Button>
          </div>
          
          <div className="flex-1 p-6">
            {producto.ingredientes.length === 0 ? (
              <div className="text-center py-10 text-text-muted border border-dashed border-border rounded-xl">Sin ingredientes asignados</div>
            ) : (
              <ul className="space-y-3">
                {producto.ingredientes.map(ing => (
                  <li key={ing.ingrediente_id} className="flex justify-between items-center p-3 rounded-xl hover:bg-surface-2 transition-colors border border-transparent hover:border-border group">
                    <div className="flex items-center gap-3">
                      <span className="font-medium text-text">{ing.nombre}</span>
                      {ing.es_alergeno && (
                        <span className="px-2 py-0.5 rounded-md text-xs font-bold bg-warning/10 text-warning border border-warning/20">⚠️ Alérgeno</span>
                      )}
                      {ing.es_removible && (
                        <span className="px-2 py-0.5 rounded-md text-xs font-bold bg-blue-500/10 text-blue-400 border border-blue-500/20">Removible</span>
                      )}
                    </div>
                    <button 
                      onClick={() => removeIngMutation.mutate({ productoId, ingredienteId: ing.ingrediente_id })}
                      className="text-danger opacity-0 group-hover:opacity-100 p-2 hover:bg-danger/10 rounded-lg transition-all"
                      title="Quitar"
                    >
                      ✖
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>

        {/* Categorías (N:N con es_principal) */}
        <div className="bg-surface border border-border rounded-2xl overflow-hidden shadow-sm flex flex-col">
          <div className="p-6 border-b border-border flex justify-between items-center bg-surface-2/30">
            <div>
              <h2 className="text-xl font-bold bg-gradient-to-r from-primary to-blue-400 bg-clip-text text-transparent">Categorías</h2>
              <p className="text-text-muted text-sm">Principal y adicionales</p>
            </div>
            <Button size="sm" onClick={() => setModalCategoria(true)} variant="secondary" className="gap-2">
              + Asignar
            </Button>
          </div>
          
          <div className="flex-1 p-6">
            {producto.categorias.length === 0 ? (
               <div className="text-center py-10 text-text-muted border border-dashed border-border rounded-xl">Sin categorías asignadas</div>
            ) : (
              <div className="space-y-2">
                {producto.categorias.map(cat => (
                  <div key={cat.id} className="flex justify-between items-center p-3 rounded-xl hover:bg-surface-2 transition-colors border border-transparent hover:border-border group">
                    <div className="flex items-center gap-3">
                      <span className="font-medium text-text">{cat.nombre}</span>
                      {cat.es_principal ? (
                        <span className="px-2 py-0.5 rounded-md text-xs font-bold bg-primary/10 text-primary border border-primary/20">★ Principal</span>
                      ) : (
                        <button
                          onClick={() => setPrincipalMutation.mutate({ productoId, categoriaId: cat.id })}
                          className="px-2 py-0.5 rounded-md text-xs font-medium text-text-muted hover:text-primary hover:bg-primary/10 border border-border transition-all"
                        >
                          Hacer principal
                        </button>
                      )}
                    </div>
                    <button 
                      onClick={() => removeCatMutation.mutate({ productoId, categoriaId: cat.id })}
                      className="text-text-muted hover:text-danger hover:bg-danger/10 rounded-full w-7 h-7 flex items-center justify-center transition-colors opacity-0 group-hover:opacity-100"
                    >
                      &times;
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Modal Añadir Ingrediente */}
      <Modal isOpen={modalIngrediente} onClose={() => setModalIngrediente(false)} title="Añadir Ingrediente">
        <form onSubmit={handleAddIngrediente} className="space-y-4">
          <div className="flex flex-col gap-1.5">
            <label className="text-sm font-medium text-text-muted">Ingrediente</label>
            <select 
              value={nuevoIng.ingrediente_id}
              onChange={(e) => setNuevoIng({ ...nuevoIng, ingrediente_id: parseInt(e.target.value) })}
              className="w-full rounded-xl border border-border bg-surface-2 px-4 py-2.5 text-sm text-text focus:outline-none focus:ring-2 focus:ring-primary/20 appearance-none"
              required
            >
              <option value={0} disabled>Selecciona un ingrediente...</option>
              {todosIngredientes?.filter(i => !producto.ingredientes.find(pi => pi.ingrediente_id === i.id)).map(ing => (
                <option key={ing.id} value={ing.id}>
                  {ing.nombre} {ing.es_alergeno ? '⚠️' : ''}
                </option>
              ))}
            </select>
          </div>
          
          <div className="flex items-center gap-3">
            <input
              type="checkbox"
              id="es_removible"
              checked={nuevoIng.es_removible}
              onChange={(e) => setNuevoIng({...nuevoIng, es_removible: e.target.checked})}
              className="w-4 h-4 rounded border-border text-primary focus:ring-primary/20"
            />
            <label htmlFor="es_removible" className="text-sm text-text">
              El cliente puede quitar este ingrediente al pedir
            </label>
          </div>

          <div className="flex justify-end gap-3 mt-8">
            <Button type="button" variant="ghost" onClick={() => setModalIngrediente(false)}>Cancelar</Button>
            <Button type="submit" isLoading={addIngMutation.isPending}>Añadir</Button>
          </div>
        </form>
      </Modal>

      {/* Modal Añadir Categoría */}
      <Modal isOpen={modalCategoria} onClose={() => setModalCategoria(false)} title="Asignar Categoría">
        <form onSubmit={handleAddCategoria} className="space-y-4">
          <div className="flex flex-col gap-1.5">
            <label className="text-sm font-medium text-text-muted">Categoría</label>
            <select 
              value={nuevaCat.categoria_id}
              onChange={(e) => setNuevaCat({...nuevaCat, categoria_id: parseInt(e.target.value)})}
              className="w-full rounded-xl border border-border bg-surface-2 px-4 py-2.5 text-sm text-text focus:outline-none focus:ring-2 focus:ring-primary/20 appearance-none"
              required
            >
              <option value={0} disabled>Selecciona una categoría...</option>
              {todasCategorias?.filter(c => 
                !producto.categorias.find(pc => pc.id === c.id)
              ).map(cat => (
                <option key={cat.id} value={cat.id}>{cat.nombre}</option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-3">
            <input
              type="checkbox"
              id="es_principal"
              checked={nuevaCat.es_principal}
              onChange={(e) => setNuevaCat({...nuevaCat, es_principal: e.target.checked})}
              className="w-4 h-4 rounded border-border text-primary focus:ring-primary/20"
            />
            <label htmlFor="es_principal" className="text-sm text-text">
              Marcar como categoría principal
            </label>
          </div>
          
          <div className="flex justify-end gap-3 mt-8">
            <Button type="button" variant="ghost" onClick={() => setModalCategoria(false)}>Cancelar</Button>
            <Button type="submit" isLoading={addCatMutation.isPending}>Asignar</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

export default ProductoDetallePage;
