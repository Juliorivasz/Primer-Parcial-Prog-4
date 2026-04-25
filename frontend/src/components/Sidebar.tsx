import { NavLink } from 'react-router-dom';
import { ChefHat, BookOpen, UtensilsCrossed } from 'lucide-react';

const Sidebar = () => {
  const navItems = [
    { name: 'Productos', path: '/productos', icon: <UtensilsCrossed className="w-5 h-5" /> },
    { name: 'Categorías', path: '/categorias', icon: <BookOpen className="w-5 h-5" /> },
    { name: 'Ingredientes', path: '/ingredientes', icon: <ChefHat className="w-5 h-5" /> },
  ];

  return (
    <aside className="w-64 bg-surface-2 border-r border-border min-h-screen flex flex-col shadow-lg">
      <div className="h-16 flex items-center px-6 border-b border-border">
        <h1 className="text-xl font-bold bg-gradient-to-r from-primary to-blue-400 bg-clip-text text-transparent">
          FoodStore Admin
        </h1>
      </div>
      
      <nav className="flex-1 py-6 px-4 space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 ${
                isActive
                  ? 'bg-primary/10 text-primary font-semibold'
                  : 'text-text-muted hover:bg-surface hover:text-text'
              }`
            }
          >
            <span className="text-xl">{item.icon}</span>
            {item.name}
          </NavLink>
        ))}
      </nav>
      
      <div className="p-4 border-t border-border text-sm text-text-muted text-center">
        Parcial 1 - UTN
      </div>
    </aside>
  );
};

export default Sidebar;
