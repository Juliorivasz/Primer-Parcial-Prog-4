import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';

const Layout = () => {
  return (
    <div className="flex min-h-screen bg-bg text-text selection:bg-primary/30">
      <Sidebar />
      <main className="flex-1 flex flex-col h-screen overflow-hidden">
        {/* Header simple por ahora */}
        <header className="h-16 flex items-center px-8 border-b border-border bg-surface/50 backdrop-blur-md">
          <h2 className="text-lg font-medium text-text-muted">Panel de Control</h2>
        </header>

        {/* Content Area con scroll */}
        <div className="flex-1 overflow-auto p-8">
          <div className="max-w-6xl mx-auto">
            <Outlet />
          </div>
        </div>
      </main>
    </div>
  );
};

export default Layout;
