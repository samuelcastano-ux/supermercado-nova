import React, { useState } from 'react';
import { ChevronDown, ChevronUp, Info } from 'lucide-react';

/**
 * Formatea valores numéricos según su unidad:
 * - moneda: Pesos colombianos COP sin decimales.
 * - %: Porcentaje con un decimal.
 * - cantidad/días/ratio: Formato decimal o entero estándar.
 */
function formatearValor(valorRaw, unidad) {
  const num = Number(valorRaw);
  if (isNaN(num)) return valorRaw;

  if (unidad === 'moneda') {
    return new Intl.NumberFormat('es-CO', {
      style: 'currency',
      currency: 'COP',
      maximumFractionDigits: 0,
    }).format(num);
  }

  if (unidad === '%') {
    return `${num.toFixed(1)}%`;
  }

  if (unidad === 'días' || unidad === 'dias') {
    return `${num.toFixed(0)} días`;
  }

  return new Intl.NumberFormat('es-CO', {
    maximumFractionDigits: 2,
  }).format(num);
}

export default function TarjetaKpi({ kpi }) {
  const [expandido, setExpandido] = useState(false);

  if (!kpi) return null;

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200/80 p-5 hover:shadow-md transition-shadow duration-200 flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between text-slate-500 mb-2">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            {kpi.nombre}
          </span>
          <Info className="w-4 h-4 text-slate-300" />
        </div>

        <div className="flex items-baseline gap-2 mb-3">
          <span className="text-2xl lg:text-3xl font-bold text-slate-800 tracking-tight">
            {formatearValor(kpi.valor, kpi.unidad)}
          </span>
        </div>
      </div>

      <div className="border-t border-slate-100 pt-3 mt-2">
        <button
          onClick={() => setExpandido(!expandido)}
          className="w-full flex items-center justify-between text-xs font-medium text-emerald-700 hover:text-emerald-800 transition-colors"
        >
          <span>{expandido ? 'Ocultar detalle' : 'Ver detalle'}</span>
          {expandido ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
        </button>

        {expandido && (
          <div className="mt-3 pt-2 text-xs text-slate-600 space-y-2 bg-slate-50 rounded-lg p-3 border border-slate-100 animate-fadeIn">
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
