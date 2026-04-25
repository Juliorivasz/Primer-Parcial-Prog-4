import { useState, useMemo } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getIngredientes, createIngrediente, updateIngrediente } from '../services/ingredienteService';
import Button from '../components/ui/Button';
import { DataTable } from '../components/ui/DataTable';
import { GenericWizardForm, type FormFieldConfig } from '../components/forms/GenericWizardForm';
import { useDebounce } from '../hooks/useDebounce';
import { Search, X } from 'lucide-react';
import type { IngredienteCreate } from '../types';
import type { ColumnDef } from '@tanstack/react-table';

const IngredientesPage = () => {
  const queryClient = useQueryClient();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedItem, setSelectedItem] = useState<any>(null);
  const [modalMode, setModalMode] = useState<'create' | 'view' | 'edit'>('create');

  // --- Filtros ---
  const [searchText, setSearchText] = useState('');
  const [alergenoFilter, setAlergenoFilter] = useState('');
  const debouncedSearch = useDebounce(searchText, 300);

  // Queries
  const { data: ingredientes, isLoading, isError } = useQuery({
    queryKey: ['ingredientes', debouncedSearch],
    queryFn: () => getIngredientes(debouncedSearch || undefined)
  });

  // Filtrado local
  const filteredData = useMemo(() => {
    if (!ingredientes) return [];
    let result = ingredientes;

    if (alergenoFilter === 'si') {
      result = result.filter((i: any) => i.es_alergeno);
    } else if (alergenoFilter === 'no') {
      result = result.filter((i: any) => !i.es_alergeno);
    }

    return result;
  }, [ingredientes, alergenoFilter]);

  // Mutations
  const createMutation = useMutation({
    mutationFn: createIngrediente,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ingredientes'] });
      setIsModalOpen(false);
    },
  });

  const updateMutation = useMutation({
    mutationFn: updateIngrediente,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ingredientes'] });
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
    setAlergenoFilter('');
  };

  const hasActiveFilters = searchText !== '' || alergenoFilter !== '';

  // Columnas para TanStack Table
  const columns = useMemo<ColumnDef<any, any>[]>(() => [
    {
      accessorKey: 'nombre',
      header: 'Nombre',
      cell: (info) => <span className="font-medium text-text">{info.getValue<string>()}</span>,
    },
    {
      accessorKey: 'descripcion',
      header: 'Descripción',
      cell: (info) => <span className="text-text-muted">{info.getValue<string>() || '-'}</span>,
    },
    {
      accessorKey: 'es_alergeno',
      header: 'Alérgeno',
      cell: (info) => {
        const isAlergeno = info.getValue<boolean>();
        return isAlergeno
          ? <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-warning/10 text-warning border border-warning/20">⚠️ Sí</span>
          : <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-surface-2 text-text-muted border border-border">No</span>;
      },
    },
  ], []);

  // Configuración de los campos del Wizard Modal
  const formFields: FormFieldConfig<IngredienteCreate>[] = [
    { 
      name: 'nombre', 
      label: 'Nombre del Ingrediente', 
      description: 'Identificador único del insumo.',
      type: 'text', 
      step: 0, 
      required: true, 
      placeholder: 'Ej: Harina' 
    },
    { 
      name: 'descripcion', 
      label: 'Descripción (Opcional)', 
      description: 'Detalles adicionales, marca o proveedor.',
      type: 'textarea', 
      step: 0, 
      placeholder: 'Ej: Harina de trigo 000' 
    },
    { 
      name: 'es_alergeno' as any, 
      label: '¿Es un alérgeno?', 
      description: 'Marcar si este ingrediente puede causar reacciones alérgicas.',
      type: 'checkbox', 
      step: 0 
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center bg-surface p-6 rounded-2xl border border-border shadow-sm">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-primary to-orange-400 bg-clip-text text-transparent">Ingredientes</h1>
          <p className="text-text-muted mt-1">Catálogo de insumos del menú</p>
        </div>
        <Button onClick={handleOpenCreate} className="gap-2 bg-orange-500 hover:bg-orange-600 focus:ring-orange-500 shadow-orange-500/25">
          <span className="text-xl">+</span> Nuevo Ingrediente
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

        <select
          value={alergenoFilter}
          onChange={(e) => setAlergenoFilter(e.target.value)}
          className="px-3 py-2.5 rounded-xl bg-surface-2 border border-border text-text text-sm focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary transition-all"
        >
          <option value="">Alérgeno: Todos</option>
          <option value="si">Solo Alérgenos</option>
          <option value="no">No Alérgenos</option>
        </select>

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
          Error al cargar los ingredientes.
        </div>
      ) : (
        <DataTable
          columns={columns}
          data={filteredData}
          onRowClick={handleRowClick}
        />
      )}

      {/* Formulario Wizard Genérico */}
      <GenericWizardForm<IngredienteCreate>
        isOpen={isModalOpen}
        onClose={() => { setIsModalOpen(false); setSelectedItem(null); setModalMode('create'); }}
        title={modalMode === 'create' ? "Crear Ingrediente" : selectedItem?.nombre || "Detalles"}
        stepNames={['Detalles del Ingrediente']}
        fields={formFields}
        defaultValues={selectedItem || { nombre: '', descripcion: '', es_alergeno: false }}
        isViewMode={modalMode === 'view'}
        onEnableEdit={() => setModalMode('edit')}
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
    </div>
  );
};

export default IngredientesPage;
