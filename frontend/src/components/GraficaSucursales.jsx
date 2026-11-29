import React from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts';
import { Building2 } from 'lucide-react';

const formatoMoneda = new Intl.NumberFormat('es-CO', {
  style: 'currency',
  currency: 'COP',
  maximumFractionDigits: 0,
});

const formatoCompacto = new Intl.NumberFormat('es-CO', {
  notation: 'compact',
});

export default function GraficaSucursales({ data }) {
  // Suma total de ventas de todas las sucursales para calcular participación
  const totalGeneral = (data || []).reduce(
    (acc, curr) => acc + (Number(curr.total_ventas) || 0),
    0
  );

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200/80 p-6 flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between mb-4">
          <div>
            <div className="flex items-center gap-2">
              <Building2 className="w-5 h-5 text-sky-600" />
              <h3 className="text-base font-bold text-slate-900 tracking-tight">
                Ventas por Sucursal
              </h3>
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              Comparativa consolidada y porcentaje de participación
            </p>
          </div>
        </div>

        {data && data.length > 0 ? (
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                <XAxis dataKey="sucursal_nombre" stroke="#94a3b8" fontSize={11} tickLine={false} />
                <YAxis
                  stroke="#94a3b8"
                  fontSize={11}
                  tickLine={false}
                  domain={[0, (max) => Math.ceil(max * 1.1)]}
                  tickFormatter={(v) => `$${formatoCompacto.format(v)}`}
                />
                <Tooltip
                  content={({ active, payload }) => {
                    if (active && payload && payload.length) {
                      const d = payload[0].payload;
                      return (
                        <div className="bg-slate-900 text-white rounded-xl p-3 shadow-lg text-xs space-y-1 border border-slate-800">
                          <p className="font-semibold text-slate-300">{d.sucursal_nombre}</p>
                          <p className="text-sky-400 font-bold">
                            Total: {formatoMoneda.format(d.total_ventas)}
                          </p>
                          <p className="text-slate-300">
                            Transacciones: <span className="font-semibold text-white">{d.cantidad_ventas || 0}</span>
                          </p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Bar
                  dataKey="total_ventas"
                  fill="#0284c7"
                  radius={[8, 8, 0, 0]}
                  maxBarSize={80}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <div className="h-56 flex items-center justify-center text-xs text-slate-400">
            No hay información de sucursales para el periodo
          </div>
        )}
      </div>

      {/* Lista de participación de sucursales con barra de progreso */}
      {data && data.length > 0 && (
        <div className="mt-5 pt-4 border-t border-slate-100 space-y-3">
          <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider">
            Participación en Ingresos
          </h4>
          <div className="space-y-2.5">
            {data.map((suc, idx) => {
              const val = Number(suc.total_ventas) || 0;
              const pct = totalGeneral > 0 ? (val / totalGeneral) * 100 : 0;

              return (
                <div key={idx} className="space-y-1">
                  <div className="flex justify-between text-xs">
                    <span className="font-medium text-slate-700">{suc.sucursal_nombre}</span>
                    <span className="font-bold text-slate-900">
                      {pct.toFixed(1)}% <span className="text-slate-400 font-normal">({formatoMoneda.format(val)})</span>
                    </span>
                  </div>
                  <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                    <div
                      className="bg-sky-600 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
