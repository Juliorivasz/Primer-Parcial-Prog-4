import { useState, useMemo } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getProductos, createProducto, updateProducto, toggleEstadoProducto } from '../services/productoService';
import Button from '../components/ui/Button';
import { DataTable } from '../components/ui/DataTable';
import { Toggle } from '../components/ui/Toggle';
import { ConfirmModal } from '../components/ui/ConfirmModal';
import { GenericWizardForm, type FormFieldConfig } from '../components/forms/GenericWizardForm';
import { useDebounce } from '../hooks/useDebounce';
import { Eye, Search, X } from 'lucide-react';
import type { ProductoCreate } from '../types';
import type { ColumnDef } from '@tanstack/react-table';

const ProductosPage = () => {
  const queryClient = useQueryClient();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedItem, setSelectedItem] = useState<any>(null);
  const [modalMode, setModalMode] = useState<'create' | 'view' | 'edit'>('create');
  const [productoToToggle, setProductoToToggle] = useState<any>(null);

  // --- Filtros ---
  const [searchText, setSearchText] = useState('');
  const [showInactivos, setShowInactivos] = useState(false);
  const [precioMin, setPrecioMin] = useState('');
  const [precioMax, setPrecioMax] = useState('');
  const debouncedSearch = useDebounce(searchText, 300);

  // Queries
  const { data: productos, isLoading, isError } = useQuery({
    queryKey: ['productos', debouncedSearch, showInactivos],
    queryFn: () => getProductos(debouncedSearch || undefined, undefined, showInactivos || undefined)
  });

  // Filtrado local
  const filteredData = useMemo(() => {
    if (!productos) return [];
    let result = productos;

    // Separar activos de inactivos
    if (showInactivos) {
      result = result.filter((p: any) => p.deleted_at !== null);
    } else {
      result = result.filter((p: any) => !p.deleted_at);
    }

    if (precioMin) {
      result = result.filter((p: any) => p.precio_base >= parseFloat(precioMin));
    }

    if (precioMax) {
      result = result.filter((p: any) => p.precio_base <= parseFloat(precioMax));
    }

    return result;
  }, [productos, precioMin, precioMax, showInactivos]);

  // Mutations
  const createMutation = useMutation({
    mutationFn: createProducto,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['productos'] });
      setIsModalOpen(false);
    },
  });

  const updateMutation = useMutation({
    mutationFn: updateProducto,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['productos'] });
    },
  });

  const toggleEstadoMutation = useMutation({
    mutationFn: toggleEstadoProducto,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['productos'] });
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
    setPrecioMin('');
    setPrecioMax('');
  };

  const hasActiveFilters = searchText !== '' || showInactivos || precioMin !== '' || precioMax !== '';

  // Columnas para la tabla
  const columns = useMemo<ColumnDef<any, any>[]>(() => [
    {
      accessorKey: 'nombre',
      header: 'Producto',
      cell: (info) => <span className="font-semibold text-text">{info.getValue<string>()}</span>,
    },
    {
      accessorKey: 'precio_base',
      header: 'Precio Base',
      cell: (info) => <span className="text-primary font-bold">${info.getValue<number>().toFixed(2)}</span>,
    },
    {
      accessorKey: 'stock_cantidad',
      header: 'Stock',
      cell: (info) => {
        const stock = info.getValue<number>();
        const alertClass = stock === 0
          ? 'bg-danger/10 text-danger border-danger/30'
          : stock <= 5
            ? 'bg-warning/10 text-warning border-warning/30'
            : 'bg-surface-2 text-text border-border';
        return (
          <span className={`px-2.5 py-1 text-xs font-semibold rounded-md border ${alertClass}`}>
            {stock} uds
          </span>
        );
      },
    },
    {
      id: 'estado',
      header: 'Estado',
      cell: ({ row }) => {
        const isInactivo = !!row.original.deleted_at;
        const disponible = row.original.disponible;
        if (isInactivo) {
          return <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-danger/10 text-danger">Dado de Baja</span>;
        }
        return disponible
          ? <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-success/10 text-success">Disponible</span>
          : <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-surface-2 text-text-muted border border-border">No Disponible</span>;
      },
    }
  ], []);

  // Configuración de los campos del Wizard Modal
  const formFields: FormFieldConfig<ProductoCreate>[] = useMemo(() => [
    { 
      name: 'nombre', 
      label: 'Nombre del Producto', 
      type: 'text', 
      step: 0, 
      required: true, 
      placeholder: 'Ej: Hamburguesa Doble' 
    },
    { 
      name: 'descripcion', 
      label: 'Descripción (Opcional)', 
      type: 'textarea', 
      step: 0, 
      placeholder: 'Ej: Doble carne, cheddar, cebolla crispy' 
    },
    {
      name: 'imagen_url',
      label: 'URL de Imagen (Opcional)',
      type: 'text',
      step: 0,
      placeholder: 'https://ejemplo.com/imagen.jpg'
    },
    { 
      name: 'precio_base', 
      label: 'Precio Base ($)', 
      type: 'number', 
      step: 1, 
      required: true,
      min: 0,
      stepIncrement: '0.01',
      placeholder: '0.00' 
    },
    {
      name: 'stock_cantidad',
      label: 'Stock Inicial',
      type: 'number',
      step: 1,
      required: true,
      min: 0,
      stepIncrement: '1',
      placeholder: '0'
    },
    { 
      name: 'disponible', 
      label: 'Producto Disponible (Visible en menú)', 
      type: 'checkbox', 
      step: 1
    }
  ], []);

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center bg-surface p-6 rounded-2xl border border-border shadow-sm">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-primary to-blue-400 bg-clip-text text-transparent">Productos</h1>
          <p className="text-text-muted mt-1">Gestión del menú final</p>
        </div>
        <Button onClick={handleOpenCreate} className="gap-2 bg-gradient-to-r from-primary to-blue-500 hover:from-primary-hover hover:to-blue-600 border-0 shadow-primary/25">
          <span className="text-xl">+</span> Nuevo Producto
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

        <div className="flex items-center gap-2">
          <input
            type="number"
            placeholder="$ Mín"
            value={precioMin}
            onChange={(e) => setPrecioMin(e.target.value)}
            className="w-20 px-3 py-2.5 rounded-xl bg-surface-2 border border-border text-text text-sm placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary transition-all [appearance:textfield] [&::-webkit-outer-spin-button]:appearance-none [&::-webkit-inner-spin-button]:appearance-none"
          />
          <span className="text-text-muted text-xs">—</span>
          <input
            type="number"
            placeholder="$ Máx"
            value={precioMax}
            onChange={(e) => setPrecioMax(e.target.value)}
            className="w-20 px-3 py-2.5 rounded-xl bg-surface-2 border border-border text-text text-sm placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary transition-all [appearance:textfield] [&::-webkit-outer-spin-button]:appearance-none [&::-webkit-inner-spin-button]:appearance-none"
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
          Error al cargar los productos.
        </div>
      ) : (
        <DataTable
          columns={columns}
          data={filteredData}
          onRowClick={handleRowClick}
          rowClassName={(row: any) => row.deleted_at ? 'opacity-50' : ''}
        />
      )}

      {/* Modal Formulario */}
      <GenericWizardForm<ProductoCreate>
        isOpen={isModalOpen}
        onClose={() => { setIsModalOpen(false); setSelectedItem(null); setModalMode('create'); }}
        title={modalMode === 'create' ? "Crear Producto" : selectedItem?.nombre || "Detalles"}
        stepNames={['Info General', 'Precio y Stock']}
        fields={formFields}
        defaultValues={selectedItem || { nombre: '', descripcion: '', imagen_url: '', precio_base: 0, stock_cantidad: 0, disponible: true }}
        isViewMode={modalMode === 'view'}
        onEnableEdit={() => setModalMode('edit')}
        headerActions={
          selectedItem && modalMode === 'view' ? (
            <div className="flex items-center gap-4 border-l border-border pl-4 ml-2">
              <Toggle 
                size="sm"
                label={selectedItem.deleted_at ? "Inactivo" : "Activo"} 
                checked={!selectedItem.deleted_at}
                onChange={() => {
                  if (!selectedItem.deleted_at) {
                    setProductoToToggle(selectedItem);
                  } else {
                    toggleEstadoMutation.mutate(selectedItem.id);
                    setSelectedItem({ ...selectedItem, deleted_at: null, disponible: true });
                  }
                }} 
              />
              <button 
                onClick={() => window.location.href = `/productos/${selectedItem.id}`}
                className="text-text-muted hover:text-primary transition-colors flex items-center gap-1"
                title="Ver Detalle"
              >
                <Eye className="w-5 h-5" />
              </button>
            </div>
          ) : null
        }
        onSubmit={async (values) => {
          const payload = { ...values };
          if (typeof payload.precio_base === "string") payload.precio_base = parseFloat(payload.precio_base);
          if (typeof payload.stock_cantidad === "string") payload.stock_cantidad = parseInt(payload.stock_cantidad as any);
          
          if (modalMode === 'edit' && selectedItem) {
            await updateMutation.mutateAsync({ id: selectedItem.id, data: payload });
            setIsModalOpen(false);
            setSelectedItem(null);
            setModalMode('create');
          } else {
            await createMutation.mutateAsync(payload);
          }
        }}
        isSubmitting={createMutation.isPending || updateMutation.isPending}
      />

      {/* Modal de Confirmación de Desactivación */}
      <ConfirmModal
        isOpen={!!productoToToggle}
        onClose={() => setProductoToToggle(null)}
        onConfirm={() => {
          toggleEstadoMutation.mutate(productoToToggle?.id);
          setSelectedItem({ ...productoToToggle, deleted_at: new Date().toISOString(), disponible: false });
          setProductoToToggle(null);
        }}
        title="Ocultar de Catálogo"
        confirmText="Sí, Ocultar"
        message={
          <>
            ¿Seguro que deseas desactivar <strong className="text-text">{productoToToggle?.nombre}</strong>?
            <div className="mt-4 p-4 bg-surface-2 border border-border rounded-xl text-text-muted text-sm font-medium">
              Al desactivarlo dejará de ser visible para los clientes en el menú final. Podrás volver a publicarlo cuando desees.
            </div>
          </>
        }
      />
    </div>
  );
};

export default ProductosPage;
