import React from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import {
  LayoutDashboard,
  ShoppingCart,
  Boxes,
  Package,
  Users,
  Truck,
  ClipboardList,
  MessageSquare,
  Bot,
  Store,
} from 'lucide-react';

const MENU_ITEMS = [
  { nombre: 'Dashboard', ruta: '/', icon: LayoutDashboard },
  { nombre: 'Ventas', ruta: '/ventas', icon: ShoppingCart },
  { nombre: 'Inventario', ruta: '/inventario', icon: Boxes },
  { nombre: 'Productos', ruta: '/productos', icon: Package },
  { nombre: 'Clientes', ruta: '/clientes', icon: Users },
  { nombre: 'Proveedores', ruta: '/proveedores', icon: Truck },
  { nombre: 'Pedidos', ruta: '/pedidos', icon: ClipboardList },
  { nombre: 'Chatbot', ruta: '/chat', icon: MessageSquare },
  { nombre: 'Agentes', ruta: '/agentes', icon: Bot },
];

export default function Layout() {
  return (
    <div className="min-h-screen flex bg-slate-100">
      {/* Barra lateral / Sidebar */}
      <aside className="w-64 bg-slate-900 text-slate-300 flex flex-col shrink-0 border-r border-slate-800">
        {/* Header de la marca */}
        <div className="h-16 flex items-center gap-3 px-6 border-b border-slate-800">
          <div className="bg-white rounded-xl p-1 shrink-0 shadow-sm flex items-center justify-center">
            <img
              src="/logo-nova.jpg"
              alt="Logo SuperMercado Nova"
              className="h-11 w-11 object-contain rounded-lg"
            />
          </div>
          <div>
            <h1 className="font-bold text-white text-base tracking-wide">SuperMercado Nova</h1>
            <p className="text-[11px] text-slate-400">ERP & Control de Operación</p>
          </div>
        </div>

        {/* Navegación lateral */}
        <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
          <div className="px-3 pb-2 text-[10px] font-bold uppercase tracking-wider text-slate-400">
            Módulos
          </div>
          {MENU_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.ruta}
                to={item.ruta}
                end={item.ruta === '/'}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                    isActive
                      ? 'bg-emerald-600 text-white shadow-sm'
                      : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/60'
                  }`
                }
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.nombre}</span>
              </NavLink>
            );
          })}
        </nav>

        {/* Footer lateral */}
        <div className="mt-auto p-4 border-t border-slate-800 text-xs flex flex-col">
          <span className="font-bold text-slate-300 text-xs">Nova ERP v1.0</span>
          <span className="text-[11px] text-slate-400">Fundamentos de Sistemas de Información</span>
        </div>
      </aside>

      {/* Contenedor principal */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Barra superior */}
        <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-8">
          <div className="flex items-center gap-2">
            <span className="text-xs font-medium text-emerald-800 bg-emerald-50 border border-emerald-200 px-2.5 py-1 rounded-full">
              Entorno Productivo
            </span>
          </div>
          <div className="text-sm text-slate-500">
            Zona horaria: <span className="font-semibold text-slate-700">America/Bogota</span>
          </div>
        </header>

        {/* Contenido de la página */}
        <main className="flex-1 overflow-y-auto p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
