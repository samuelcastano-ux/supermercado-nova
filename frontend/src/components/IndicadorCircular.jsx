import React, { useState } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer } from 'recharts';
import { ChevronDown, ChevronUp, Info } from 'lucide-react';

/**
 * Obtiene el color correspondiente según el tipo de indicador y su umbral:
 * - Agotamiento: <= 3 verde, <= 7 naranja, > 7 rojo.
 * - Margen bruto: >= 25 verde, >= 15 naranja, < 15 rojo.
 * - Cumplimiento: >= 90 verde, >= 70 naranja, < 70 rojo.
 */
function obtenerColor(nombre, valorNum) {
  const n = nombre.toLowerCase();

  if (n.includes('agotamiento')) {
    if (valorNum <= 3) return '#16a34a'; // verde
    if (valorNum <= 7) return '#f59e0b'; // naranja
    return '#dc2626'; // rojo
  }

  if (n.includes('margen')) {
    if (valorNum >= 25) return '#16a34a'; // verde
    if (valorNum >= 15) return '#f59e0b'; // naranja
    return '#dc2626'; // rojo
  }

  if (n.includes('cumplimiento')) {
    if (valorNum >= 90) return '#16a34a'; // verde
    if (valorNum >= 70) return '#f59e0b'; // naranja
    return '#dc2626'; // rojo
  }

  return '#0f2a4a';
}

export default function IndicadorCircular({ kpi }) {
  const [expandido, setExpandido] = useState(false);

  if (!kpi) return null;

  const valorNum = Number(kpi.valor) || 0;
  const colorPrincipal = obtenerColor(kpi.nombre, valorNum);

  // El anillo representa el valor entre 0 y 100
  const valorGrafica = Math.min(Math.max(valorNum, 0), 100);
  const dataPie = [
    { name: 'Valor', value: valorGrafica },
    { name: 'Restante', value: 100 - valorGrafica },
  ];

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200/80 p-6 flex flex-col justify-between hover:shadow-md transition-shadow">
      <div className="flex flex-col items-center text-center">
        {/* Contenedor del anillo con texto centrado */}
        <div className="relative w-32 h-32 flex items-center justify-center">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={dataPie}
                cx="50%"
                cy="50%"
                innerRadius={38}
                outerRadius={50}
                startAngle={90}
                endAngle={-270}
                dataKey="value"
                stroke="none"
              >
                <Cell fill={colorPrincipal} />
                <Cell fill="#f1f5f9" />
              </Pie>
            </PieChart>
          </ResponsiveContainer>
          <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
            <span className="text-xl font-bold text-slate-900 tracking-tight">
              {valorNum.toFixed(1)}%
            </span>
          </div>
        </div>

        {/* Nombre del indicador */}
        <h3 className="mt-2 text-sm font-bold text-slate-800 tracking-wide">
          {kpi.nombre}
        </h3>
        <span className="text-xs text-slate-400 mt-0.5">Indicador de eficiencia</span>
      </div>

      {/* Botón Ver detalle */}
      <div className="border-t border-slate-100 pt-3 mt-4">
        <button
          onClick={() => setExpandido(!expandido)}
          className="w-full flex items-center justify-between text-xs font-semibold text-emerald-700 hover:text-emerald-800 transition-colors"
        >
          <span>{expandido ? 'Ocultar detalle' : 'Ver detalle'}</span>
          {expandido ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
        </button>

        {expandido && (
          <div className="mt-3 pt-2 text-left text-xs text-slate-600 space-y-2 bg-slate-50 rounded-xl p-3 border border-slate-100">
            <div>
              <span className="font-semibold text-slate-700">Definición: </span>
              {kpi.definicion}
            </div>
            <div>
              <span className="font-semibold text-slate-700">Fórmula: </span>
              <code className="bg-slate-200 px-1 py-0.5 rounded text-[11px] text-slate-800 font-mono">
                {kpi.formula}
              </code>
            </div>
            {kpi.periodo && (
              <div>
                <span className="font-semibold text-slate-700">Periodo: </span>
                {kpi.periodo.desde} al {kpi.periodo.hasta}
              </div>
            )}
            {kpi.fuente && Array.isArray(kpi.fuente) && (
              <div>
                <span className="font-semibold text-slate-700">Fuentes: </span>
                {kpi.fuente.join(', ')}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
