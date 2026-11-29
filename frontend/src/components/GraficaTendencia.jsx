import React from 'react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts';
import { TrendingUp } from 'lucide-react';

const formatoMoneda = new Intl.NumberFormat('es-CO', {
  style: 'currency',
  currency: 'COP',
  maximumFractionDigits: 0,
});

const formatoCompacto = new Intl.NumberFormat('es-CO', {
  notation: 'compact',
});

export default function GraficaTendencia({ data }) {
  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200/80 p-6 flex flex-col justify-between">
      <div className="flex items-center justify-between mb-4">
        <div>
          <div className="flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-emerald-600" />
            <h3 className="text-base font-bold text-slate-900 tracking-tight">
              Tendencia de Ventas
            </h3>
          </div>
          <p className="text-xs text-slate-500 mt-0.5">
            Evolución diaria de ingresos en el periodo seleccionado
          </p>
        </div>
      </div>

      {data && data.length > 0 ? (
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
              <defs>
                <linearGradient id="colorVentas" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#16a34a" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#16a34a" stopOpacity={0.0} />
                </linearGradient>
              </defs>
              {/* Rejilla horizontal suave sin líneas verticales */}
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
              <XAxis
                dataKey="fechaCorta"
                stroke="#94a3b8"
                fontSize={11}
                tickLine={false}
              />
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
                        <p className="font-semibold text-slate-300">Fecha: {d.fechaIso}</p>
                        <p className="text-emerald-400 font-bold">
                          Total: {formatoMoneda.format(d.total_ventas)}
                        </p>
                        <p className="text-slate-300">
                          Ventas: <span className="font-semibold text-white">{d.cantidad_ventas || 0}</span>
                        </p>
                      </div>
                    );
                  }
                  return null;
                }}
              />
              <Area
                type="monotone"
                dataKey="total_ventas"
                stroke="#16a34a"
                strokeWidth={2.5}
                fillOpacity={1}
                fill="url(#colorVentas)"
                dot={false}
                activeDot={{ r: 6, fill: '#16a34a', stroke: '#fff', strokeWidth: 2 }}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      ) : (
        <div className="h-72 flex items-center justify-center text-xs text-slate-400">
          No hay ventas registradas en las fechas seleccionadas
        </div>
      )}
    </div>
  );
}
