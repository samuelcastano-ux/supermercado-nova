import React, { useState } from 'react';
import {
  DollarSign,
  Receipt,
  AlertTriangle,
  Users2,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
} from 'recharts';

const formatoMoneda = new Intl.NumberFormat('es-CO', {
  style: 'currency',
  currency: 'COP',
  maximumFractionDigits: 0,
});

const formatoNumero = new Intl.NumberFormat('es-CO', {
  maximumFractionDigits: 0,
});

export default function TarjetaCifra({ kpi, sparklineData = null }) {
  const [expandido, setExpandido] = useState(false);

  if (!kpi) return null;

  const nombreLower = kpi.nombre.toLowerCase();
  const valorNum = Number(kpi.valor) || 0;

  // Icono y color suave según el indicador
  let Icono = DollarSign;
  let iconoBg = 'bg-emerald-50 text-emerald-600';
  let valorFormateado = kpi.valor;

  if (nombreLower.includes('ventas totales')) {
    Icono = DollarSign;
    iconoBg = 'bg-emerald-50 text-emerald-600';
    valorFormateado = formatoMoneda.format(valorNum);
  } else if (nombreLower.includes('ticket promedio')) {
    Icono = Receipt;
    iconoBg = 'bg-sky-50 text-sky-600';
    valorFormateado = formatoMoneda.format(valorNum);
  } else if (nombreLower.includes('rotación') || nombreLower.includes('rotacion')) {
    Icono = AlertTriangle;
    iconoBg = 'bg-amber-50 text-amber-600';
    valorFormateado = `${formatoNumero.format(valorNum)} productos`;
  } else if (nombreLower.includes('recurrentes') || nombreLower.includes('clientes')) {
    Icono = Users2;
    iconoBg = 'bg-indigo-50 text-indigo-600';
    valorFormateado = `${formatoNumero.format(valorNum)} clientes`;
  }

  const esVentasTotales = nombreLower.includes('ventas totales');

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-slate-200/80 p-6 flex flex-col justify-between hover:shadow-md transition-shadow">
      <div>
        <div className="flex items-center justify-between mb-3">
          <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
            {kpi.nombre}
          </span>
          <div className={`w-9 h-9 rounded-xl flex items-center justify-center ${iconoBg}`}>
            <Icono className="w-5 h-5" />
          </div>
        </div>

        <div className="text-2xl lg:text-3xl font-extrabold text-slate-900 tracking-tight">
          {valorFormateado}
        </div>

        {/* Sparkline en su propio contenedor con altura fija de 40px y margen superior */}
        {esVentasTotales && sparklineData && sparklineData.length > 0 && (
          <div className="h-10 w-full mt-3">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={sparklineData}>
                <Line
                  type="monotone"
                  dataKey="total_ventas"
                  stroke="#16a34a"
                  strokeWidth={2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {/* Botón Ver detalle debajo, sin superposición */}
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
