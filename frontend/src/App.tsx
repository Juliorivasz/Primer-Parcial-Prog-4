import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import CategoriasPage from './pages/CategoriasPage';
import IngredientesPage from './pages/IngredientesPage';
import ProductosPage from './pages/ProductosPage';
import ProductoDetallePage from './pages/ProductoDetallePage';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          {/* Redirección por defecto */}
          <Route index element={<Navigate to="/productos" replace />} />
          
          {/* Rutas Principales */}
          <Route path="categorias" element={<CategoriasPage />} />
          <Route path="ingredientes" element={<IngredientesPage />} />
          <Route path="productos" element={<ProductosPage />} />
          <Route path="productos/:id" element={<ProductoDetallePage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
