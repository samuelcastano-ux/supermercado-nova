import React, { useEffect, useState } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';
import { ShieldCheck, RefreshCw } from 'lucide-react';
import { listarInventario } from '../api/cliente';

export default function SaludInventario({ sucursalId }) {
  const [inventario, setInventario] = useState([]);
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    async function cargar() {
      setCargando(true);
      try {
        const data = await listarInventario({
          sucursal_id: sucursalId ? Number(sucursalId) : undefined,
        });
        setInventario(data || []);
      } catch (err) {
        console.error('Error al cargar inventario para salud:', err);
      } finally {
        setCargando(false);
      }
    }
    cargar();
  }, [sucursalId]);

  // Clasificación en cliente:
  // - Agotado: cantidad = 0
  // - Bajo mínimo: cantidad > 0 y cantidad < stock_minimo
  // - OK: el resto
  let countAgotado = 0;
  let countBajoMinimo = 0;
  let countOk = 0;

  for (const item of inventario) {
    const cant = Number(item.cantidad) || 0;
    const min = Number(item.stock_minimo) || 0;
    if (cant === 0) {
      countAgotado++;
    } else if (cant < min) {
      countBajoMinimo++;
    } else {
      countOk++;
    }
  }

  const total = inventario.length;
  const pctOk = total > 0 ? (countOk / total) * 100 : 0;
  const pctBajoMinimo = total > 0 ? (countBajoMinimo / total) * 100 : 0;
  const pctAgotado = total > 0 ? (countAgotado / total) * 100 : 0;

  const dataDonut = [
    { name: 'OK', value: countOk, color: '#16a34a' },
    { name: 'Bajo mínimo', value: countBajoMinimo, color: '#f59e0b' },
    { name: 'Agotado', value: countAgotado, color: '#dc2626' },
  ];

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200/80 p-6 flex flex-col justify-between">
      <div>
        <div className="flex items-center gap-2 mb-1">
          <ShieldCheck className="w-5 h-5 text-emerald-600" />
          <h3 className="text-base font-bold text-slate-900 tracking-tight">
            Salud del Inventario
          </h3>
        </div>
        <p className="text-xs text-slate-500 mb-4">
          Disponibilidad y estado de abastecimiento en góndola
        </p>

        {cargando ? (
          <div className="h-48 flex items-center justify-center text-slate-400">
            <RefreshCw className="w-6 h-6 animate-spin text-emerald-600 mr-2" />
            <span className="text-xs">Evaluando inventario...</span>
          </div>
        ) : total === 0 ? (
          <div className="h-48 flex items-center justify-center text-xs text-slate-400">
            No hay registros de inventario disponibles
          </div>
        ) : (
          <div className="flex flex-col items-center">
            {/* Donut grande con el porcentaje de productos OK */}
            <div className="relative w-44 h-44">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Tooltip
                    content={({ active, payload }) => {
                      if (active && payload && payload.length) {
                        const d = payload[0].payload;
                        const p = total > 0 ? ((d.value / total) * 100).toFixed(1) : 0;
                        return (
                          <div className="bg-slate-900 text-white rounded-lg p-2 text-xs shadow-md">
                            <span className="font-semibold">{d.name}: </span>
                            {d.value} ({p}%)
                          </div>
                        );
                      }
                      return null;
                    }}
                  />
                  <Pie
                    data={dataDonut}
                    cx="50%"
                    cy="50%"
                    innerRadius={52}
                    outerRadius={68}
                    dataKey="value"
                    stroke="#fff"
                    strokeWidth={2}
                  >
                    {dataDonut.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>
              <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
                <span className="text-2xl font-extrabold text-slate-900 tracking-tight">
                  {pctOk.toFixed(0)}%
                </span>
                <span className="text-[11px] font-semibold text-emerald-700">Abastecido</span>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Tres filas con punto de color */}
      <div className="mt-4 pt-4 border-t border-slate-100 space-y-2 text-xs">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-600 shrink-0" />
            <span className="text-slate-700 font-medium">OK (Suficiente)</span>
          </div>
          <span className="font-bold text-slate-900">
            {countOk} <span className="text-slate-400 font-normal">({pctOk.toFixed(1)}%)</span>
          </span>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-amber-500 shrink-0" />
            <span className="text-slate-700 font-medium">Bajo mínimo</span>
          </div>
          <span className="font-bold text-slate-900">
            {countBajoMinimo} <span className="text-slate-400 font-normal">({pctBajoMinimo.toFixed(1)}%)</span>
          </span>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-red-600 shrink-0" />
            <span className="text-slate-700 font-medium">Agotado</span>
          </div>
          <span className="font-bold text-slate-900">
            {countAgotado} <span className="text-slate-400 font-normal">({pctAgotado.toFixed(1)}%)</span>
          </span>
        </div>
      </div>
    </div>
  );
}
