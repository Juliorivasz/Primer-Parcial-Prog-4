import { useState, useMemo } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getCategorias, createCategoria, updateCategoria, toggleEstadoCategoria } from '../services/categoriaService';
import Button from '../components/ui/Button';
import { DataTable } from '../components/ui/DataTable';
import { Toggle } from '../components/ui/Toggle';
import { ConfirmModal } from '../components/ui/ConfirmModal';
import { GenericWizardForm, type FormFieldConfig } from '../components/forms/GenericWizardForm';
import { useDebounce } from '../hooks/useDebounce';
import { Search, X } from 'lucide-react';
import type { CategoriaCreate } from '../types';
import type { ColumnDef } from '@tanstack/react-table';

const CategoriasPage = () => {
  const queryClient = useQueryClient();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedItem, setSelectedItem] = useState<any>(null);
  const [modalMode, setModalMode] = useState<'create' | 'view' | 'edit'>('create');
  const [categoriaToDelete, setCategoriaToDelete] = useState<any>(null);

  // --- Filtros ---
  const [searchText, setSearchText] = useState('');
  const [showInactivos, setShowInactivos] = useState(false);
  const debouncedSearch = useDebounce(searchText, 300);

  // Queries
  const { data: categorias, isLoading, isError } = useQuery({
    queryKey: ['categorias', debouncedSearch, showInactivos],
    queryFn: () => getCategorias(debouncedSearch || undefined, showInactivos || undefined)
  });

  // Todas las categorías para el select de parent_id
  const { data: allCategorias } = useQuery({
    queryKey: ['categorias-all'],
    queryFn: () => getCategorias()
  });

  // Filtro local: separar activos de inactivos
  const filteredData = useMemo(() => {
    if (!categorias) return [];
    if (showInactivos) {
      return categorias.filter((c: any) => c.deleted_at !== null);
    }
    return categorias.filter((c: any) => !c.deleted_at);
  }, [categorias, showInactivos]);

  // Mutations
  const createMutation = useMutation({
    mutationFn: createCategoria,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['categorias'] });
      setIsModalOpen(false);
    },
  });

  const updateMutation = useMutation({
    mutationFn: updateCategoria,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['categorias'] });
    },
  });

  const toggleEstadoMutation = useMutation({
    mutationFn: toggleEstadoCategoria,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['categorias'] });
    },
  });

  const handleOpenCreate = () => {
    setSelectedItem(null);
    setModalMode('create');
    setIsModalOpen(true);
  };

  const handleRowClick = (row: any) => {
    setSelectedItem(row);
    setModalMode('view');
    setIsModalOpen(true);
  };

  const resetFilters = () => {
    setSearchText('');
    setShowInactivos(false);
  };

  const hasActiveFilters = searchText !== '' || showInactivos;

  // Opciones de categoría padre
  const parentOptions = useMemo(() => {
    return (allCategorias || [])
      .filter((c: any) => !selectedItem || c.id !== selectedItem.id)
      .map((c: any) => ({ label: c.nombre, value: c.id }));
  }, [allCategorias, selectedItem]);

  // Columnas TanStack
  const columns = useMemo<ColumnDef<any, any>[]>(() => [
    {
      accessorKey: 'nombre',
      header: 'Nombre de Categoría',
      cell: (info) => <span className="font-semibold text-text">{info.getValue<string>()}</span>,
    },
    {
      accessorKey: 'descripcion',
      header: 'Descripción',
      cell: (info) => <span className="text-text-muted">{info.getValue<string>() || '-'}</span>,
    },
    {
      id: 'parent',
      header: 'Categoría Padre',
      cell: ({ row }) => {
        const parentId = row.original.parent_id;
        const parent = (allCategorias || []).find((c: any) => c.id === parentId);
        return <span className="text-text-muted">{parent ? parent.nombre : '-'}</span>;
      },
    },
    {
      id: 'estado',
      header: 'Estado',
      cell: ({ row }) => {
        const isInactivo = !!row.original.deleted_at;
        return isInactivo
          ? <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-danger/10 text-danger">Inactivo</span>
          : <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-success/10 text-success">Activo</span>;
      },
    }
  ], [allCategorias]);

  const formFields: FormFieldConfig<CategoriaCreate>[] = useMemo(() => [
    { 
      name: 'nombre', 
      label: 'Nombre de Categoría', 
      type: 'text', 
      step: 0, 
      required: true, 
      placeholder: 'Ej: Pizzas' 
    },
    { 
      name: 'descripcion', 
      label: 'Descripción (Opcional)', 
      type: 'textarea', 
      step: 0, 
      placeholder: 'Ej: Pizzas caseras a la piedra' 
    },
    {
      name: 'imagen_url',
      label: 'URL de Imagen (Opcional)',
      type: 'text',
      step: 0,
      placeholder: 'https://ejemplo.com/imagen.jpg'
    },
    {
      name: 'parent_id' as any,
      label: 'Categoría Padre (Opcional)',
      type: 'select',
      step: 0,
      options: parentOptions,
    }
  ], [parentOptions]);

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center bg-surface p-6 rounded-2xl border border-border shadow-sm">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-primary to-blue-400 bg-clip-text text-transparent">Categorías</h1>
          <p className="text-text-muted mt-1">Clasificación jerárquica del menú</p>
        </div>
        <Button onClick={handleOpenCreate} className="gap-2 bg-primary hover:bg-primary-hover shadow-primary/25">
          <span className="text-xl">+</span> Nueva Categoría
        </Button>
      </div>

      {/* Barra de Filtros */}
      <div className="flex flex-wrap items-center gap-4 bg-surface p-4 rounded-2xl border border-border shadow-sm">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
          <input
            type="text"
            placeholder="Buscar por nombre..."
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-surface-2 border border-border text-text text-sm placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary transition-all"
          />
        </div>

        <Toggle
          size="sm"
          label="Mostrar inactivos"
          checked={showInactivos}
          onChange={setShowInactivos}
        />

        {hasActiveFilters && (
          <button
            onClick={resetFilters}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold text-text-muted hover:text-danger hover:bg-danger/10 border border-border transition-all"
          >
            <X className="w-3.5 h-3.5" /> Limpiar
          </button>
        )}
      </div>

      {isLoading ? (
        <div className="flex justify-center py-20">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary"></div>
        </div>
      ) : isError ? (
        <div className="bg-danger/10 border border-danger text-danger p-4 rounded-xl text-center">
          Error al cargar categorías.
        </div>
      ) : (
        <DataTable
          columns={columns}
          data={filteredData}
          onRowClick={handleRowClick}
          rowClassName={(row: any) => row.deleted_at ? 'opacity-50' : ''}
        />
      )}

      {/* Formulario Modal Genérico */}
      <GenericWizardForm<CategoriaCreate>
        isOpen={isModalOpen}
        onClose={() => { setIsModalOpen(false); setSelectedItem(null); setModalMode('create'); }}
        title={modalMode === 'create' ? "Crear Categoría" : selectedItem?.nombre || "Detalles"}
        stepNames={['Detalles de la Categoría']}
        fields={formFields}
        defaultValues={selectedItem || { nombre: '', descripcion: '', imagen_url: '', parent_id: null }}
        isViewMode={modalMode === 'view'}
        onEnableEdit={() => setModalMode('edit')}
        headerActions={
          selectedItem && modalMode === 'view' ? (
            <Toggle 
              size="sm"
              label={selectedItem.deleted_at ? "Inactivo" : "Activo"} 
              checked={!selectedItem.deleted_at}
              onChange={() => {
                if (!selectedItem.deleted_at) {
                  setCategoriaToDelete(selectedItem);
                } else {
                  toggleEstadoMutation.mutate(selectedItem.id);
                  setSelectedItem({ ...selectedItem, deleted_at: null });
                }
              }} 
            />
          ) : null
        }
        onSubmit={async (values) => {
          if (modalMode === 'edit' && selectedItem) {
            await updateMutation.mutateAsync({ id: selectedItem.id, data: values });
            setIsModalOpen(false);
            setSelectedItem(null);
            setModalMode('create');
          } else {
            await createMutation.mutateAsync(values);
          }
        }}
        isSubmitting={createMutation.isPending || updateMutation.isPending}
      />

      {/* Modal de Alerta de Borrado */}
      <ConfirmModal
        isOpen={!!categoriaToDelete}
        onClose={() => setCategoriaToDelete(null)}
        onConfirm={() => {
          toggleEstadoMutation.mutate(categoriaToDelete?.id);
          setSelectedItem({ ...categoriaToDelete, deleted_at: new Date().toISOString() });
          setCategoriaToDelete(null);
        }}
        title="Alerta de Baja"
        confirmText="Sí, Desactivar"
        message={
          <>
            ¿Seguro que deseas dar de baja la categoría <strong className="text-text">{categoriaToDelete?.nombre}</strong>?
          </>
        }
      />
    </div>
  );
};

export default CategoriasPage;
