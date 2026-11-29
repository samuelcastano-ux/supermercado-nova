import React, { useEffect, useState } from 'react';
import {
  Calendar,
  Building2,
  RefreshCw,
  AlertCircle,
  TrendingUp,
  PackageCheck,
  ShieldAlert,
  FileSpreadsheet,
  Layers,
  CheckCircle2,
  X,
} from 'lucide-react';
import { getSucursales, getKpiResumen } from '../api/cliente';
import TarjetaCifra from '../components/TarjetaCifra';
import IndicadorCircular from '../components/IndicadorCircular';
import GraficaTendencia from '../components/GraficaTendencia';
import GraficaSucursales from '../components/GraficaSucursales';
import SaludInventario from '../components/SaludInventario';

const formatoMoneda = new Intl.NumberFormat('es-CO', {
  style: 'currency',
  currency: 'COP',
  maximumFractionDigits: 0,
});

export default function Dashboard() {
  // Filtros
  const [sucursalId, setSucursalId] = useState('');
  const [desde, setDesde] = useState('2026-10-28');
  const [hasta, setHasta] = useState('2026-11-26');

  // Estados de datos
  const [sucursales, setSucursales] = useState([]);
  const [resumen, setResumen] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState(null);
  const [mensajeReporte, setMensajeReporte] = useState(null);

  // Cargar sucursales al inicio
  useEffect(() => {
    async function cargarSucursales() {
      try {
        const data = await getSucursales();
        setSucursales(data || []);
      } catch (err) {
        console.error('Error al cargar sucursales:', err);
      }
    }
    cargarSucursales();
  }, []);

  // Cargar resumen de KPIs
  const cargarDatos = async () => {
    setCargando(true);
    setError(null);
    try {
      const data = await getKpiResumen({
        desde,
        hasta,
        sucursalId: sucursalId ? Number(sucursalId) : null,
      });
      setResumen(data);
    } catch (err) {
      setError(err.message || 'Error al consultar los datos del dashboard');
    } finally {
      setCargando(false);
    }
  };

  useEffect(() => {
    cargarDatos();
  }, []);

  // Descarga de reporte CSV con filtros activos
  const handleDescargarReporte = () => {
    const params = new URLSearchParams();
    if (desde) params.append('desde', desde);
    if (hasta) params.append('hasta', hasta);
    if (sucursalId) params.append('sucursal_id', sucursalId);

    const query = params.toString();
    const url = `http://127.0.0.1:8000/reportes/ventas.csv${query ? `?${query}` : ''}`;

    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'reporte_ventas.csv');
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    setMensajeReporte('Descarga iniciada: reporte_ventas.csv generado con los filtros actuales.');
  };

  // Preparar datos de ventas por día rellenando días sin ventas entre "desde" y "hasta" con 0
  const prepararVentasPorDia = () => {
    if (!resumen || !resumen.ventas_por_dia) return [];

    const mapaVentas = new Map();
    for (const item of resumen.ventas_por_dia) {
      mapaVentas.set(item.fecha, {
        total: Number(item.total_ventas) || 0,
        cantidad: Number(item.cantidad_ventas) || 0,
      });
    }

    const resultado = [];
    if (desde && hasta) {
      try {
        const [dAnio, dMes, dDia] = desde.split('-').map(Number);
        const [hAnio, hMes, hDia] = hasta.split('-').map(Number);
        const fechaActual = new Date(dAnio, dMes - 1, dDia);
        const fechaFin = new Date(hAnio, hMes - 1, hDia);

        while (fechaActual <= fechaFin) {
          const a = fechaActual.getFullYear();
          const m = String(fechaActual.getMonth() + 1).padStart(2, '0');
          const d = String(fechaActual.getDate()).padStart(2, '0');
          const fechaIso = `${a}-${m}-${d}`;
          const fechaCorta = `${d}/${m}`;
          const dataExistente = mapaVentas.get(fechaIso) || { total: 0, cantidad: 0 };

          resultado.push({
            fechaIso,
            fechaCorta,
            total_ventas: dataExistente.total,
            cantidad_ventas: dataExistente.cantidad,
          });

          fechaActual.setDate(fechaActual.getDate() + 1);
        }
      } catch {
        // Fallback a los datos directos
      }
    }

    if (resultado.length === 0) {
      return resumen.ventas_por_dia.map((item) => {
        const partes = item.fecha.split('-');
        const fechaCorta = partes.length >= 3 ? `${partes[2]}/${partes[1]}` : item.fecha;
        return {
          fechaIso: item.fecha,
          fechaCorta,
          total_ventas: Number(item.total_ventas) || 0,
          cantidad_ventas: Number(item.cantidad_ventas) || 0,
        };
      });
    }

    return resultado;
  };

  const datosVentasPorDia = prepararVentasPorDia();
  const datosVentasPorSucursal = resumen?.ventas_por_sucursal || [];

  // Separar los KPIs en 2 grupos: Indicadores Circulares y Tarjetas de Cifra
  const kpis = resumen?.kpis || [];
  const esCircular = (nombre) => {
    const n = nombre.toLowerCase();
    return (
      n.includes('agotamiento') ||
      n.includes('margen') ||
      n.includes('cumplimiento')
    );
  };

  const kpisCirculares = kpis.filter((k) => esCircular(k.nombre));
  const kpisCifras = kpis.filter((k) => !esCircular(k.nombre));

  // Generar interpretación basada en reglas deterministas
  const generarInterpretacion = () => {
    if (!resumen) return null;

    const lineas = [];
    const { kpis: arrKpis, ventas_por_sucursal: sucursalesVentas } = resumen;

    if (sucursalesVentas && sucursalesVentas.length > 0) {
      const mejorSucursal = [...sucursalesVentas].sort(
        (a, b) => Number(b.total_ventas) - Number(a.total_ventas)
      )[0];
      lineas.push(
        `La sucursal con mayor venta es ${mejorSucursal.sucursal_nombre} con ${formatoMoneda.format(
          mejorSucursal.total_ventas
        )}.`
      );
    }

    const kpiAgotamiento = arrKpis?.find((k) => k.nombre.toLowerCase().includes('agotamiento'));
    if (kpiAgotamiento) {
      const pct = Number(kpiAgotamiento.valor).toFixed(1);
      lineas.push(
        `El nivel de agotamiento en el periodo es de ${pct}% de productos sin inventario en góndola.`
      );
    }

    const kpiBajaRot = arrKpis?.find((k) => k.nombre.toLowerCase().includes('rotación') || k.nombre.toLowerCase().includes('rotacion'));
    if (kpiBajaRot) {
      const cantidad = Number(kpiBajaRot.valor);
      lineas.push(
        `Hay ${cantidad} productos de baja rotación en los últimos 30 días con ventas por debajo del umbral mínimo.`
      );
    }

    return lineas;
  };

  const interpretaciones = generarInterpretacion();

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* Encabezado y Acciones Rápidas */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Panel de Control General</h1>
          <p className="text-sm text-slate-500">Métricas clave, analítica de ventas y estado de inventario</p>
        </div>

        {/* Acciones Rápidas */}
        <div className="flex items-center gap-3">
          <div className="bg-white border border-slate-200 rounded-2xl p-1.5 flex items-center gap-2 shadow-sm">
            <button
              onClick={() => (window.location.href = '/ventas')}
              className="px-3 py-1.5 text-xs font-semibold text-slate-700 hover:text-emerald-700 hover:bg-slate-50 rounded-xl transition-colors flex items-center gap-1.5"
            >
              <PackageCheck className="w-4 h-4 text-emerald-600" />
              <span>Registrar venta</span>
            </button>
            <span className="h-4 w-px bg-slate-200" />
            <button
              onClick={() => (window.location.href = '/inventario')}
              className="px-3 py-1.5 text-xs font-semibold text-slate-700 hover:text-emerald-700 hover:bg-slate-50 rounded-xl transition-colors flex items-center gap-1.5"
            >
              <Layers className="w-4 h-4 text-blue-600" />
              <span>Ver inventario</span>
            </button>
            <span className="h-4 w-px bg-slate-200" />
            <button
              onClick={handleDescargarReporte}
              className="px-3 py-1.5 text-xs font-semibold text-slate-700 hover:text-emerald-700 hover:bg-slate-50 rounded-xl transition-colors flex items-center gap-1.5"
            >
              <FileSpreadsheet className="w-4 h-4 text-slate-600" />
              <span>Ver reporte</span>
            </button>
          </div>
        </div>
      </div>

      {/* Alerta de confirmación de reporte */}
      {mensajeReporte && (
        <div className="bg-emerald-50 border border-emerald-200 rounded-xl p-4 flex items-center justify-between gap-3 text-emerald-800">
          <div className="flex items-center gap-2 text-xs font-medium">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>{mensajeReporte}</span>
          </div>
          <button onClick={() => setMensajeReporte(null)} className="text-emerald-600 hover:text-emerald-800">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Barra de Filtros */}
      <div className="bg-white rounded-2xl shadow-sm border border-slate-200/80 p-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-5">
            {/* Filtro Sucursal */}
            <div className="flex items-center gap-2">
              <Building2 className="w-4 h-4 text-slate-400" />
              <label className="text-xs font-semibold text-slate-600">Sucursal:</label>
              <select
                value={sucursalId}
                onChange={(e) => setSucursalId(e.target.value)}
                className="bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-emerald-500 font-medium"
              >
                <option value="">Todas las sucursales</option>
                {sucursales.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.nombre} ({s.ciudad})
                  </option>
                ))}
              </select>
            </div>

            {/* Filtro Desde */}
            <div className="flex items-center gap-2">
              <Calendar className="w-4 h-4 text-slate-400" />
              <label className="text-xs font-semibold text-slate-600">Desde:</label>
              <input
                type="date"
                value={desde}
                onChange={(e) => setDesde(e.target.value)}
                className="bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-emerald-500 font-medium"
              />
            </div>

            {/* Filtro Hasta */}
            <div className="flex items-center gap-2">
              <Calendar className="w-4 h-4 text-slate-400" />
              <label className="text-xs font-semibold text-slate-600">Hasta:</label>
              <input
                type="date"
                value={hasta}
                onChange={(e) => setHasta(e.target.value)}
                className="bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-emerald-500 font-medium"
              />
            </div>
          </div>

          {/* Botón Actualizar */}
          <button
            onClick={cargarDatos}
            disabled={cargando}
            className="flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white px-5 py-2.5 rounded-xl text-xs font-bold shadow-sm transition-all disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${cargando ? 'animate-spin' : ''}`} />
            <span>Actualizar</span>
          </button>
        </div>
      </div>

      {/* Manejo de Estados: Error */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-2xl p-5 flex items-start gap-3 text-red-800">
          <AlertCircle className="w-5 h-5 shrink-0 text-red-600 mt-0.5" />
          <div>
            <h4 className="text-sm font-bold">Error al obtener información</h4>
            <p className="text-xs text-red-700 mt-0.5">{error}</p>
          </div>
        </div>
      )}

      {/* Manejo de Estados: Cargando */}
      {cargando && !resumen && !error && (
        <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-16 text-center text-slate-500">
          <RefreshCw className="w-8 h-8 mx-auto animate-spin text-emerald-600 mb-3" />
          <p className="text-sm font-semibold">Cargando métricas y análisis de datos...</p>
        </div>
      )}

      {/* Contenido Principal con Datos */}
      {resumen && (
        <>
          {/* SECCIÓN 1: Tarjetas de Cifra (Ventas Totales con sparkline, Ticket promedio, Rotación, Clientes) */}
          <div className="space-y-3">
            <div>
              <h2 className="text-base font-bold text-slate-900 tracking-tight">
                Métricas Financieras y de Operación
              </h2>
              <p className="text-xs text-slate-500">
                Resumen de ingresos, transacciones y rotación en el periodo
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
              {kpisCifras.map((kpi, idx) => (
                <TarjetaCifra
                  key={idx}
                  kpi={kpi}
                  sparklineData={datosVentasPorDia}
                />
              ))}
            </div>
          </div>

          {/* SECCIÓN 2: Indicadores Circulares (Agotamiento, Margen Bruto, Cumplimiento) */}
          <div className="space-y-3">
            <div>
              <h2 className="text-base font-bold text-slate-900 tracking-tight">
                Eficiencia y Calidad de Servicio
              </h2>
              <p className="text-xs text-slate-500">
                Indicadores porcentuales de rendimiento con semaforización automática
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              {kpisCirculares.map((kpi, idx) => (
                <IndicadorCircular key={idx} kpi={kpi} />
              ))}
            </div>
          </div>

          {/* SECCIÓN 3: Gráficos de Tendencia y Salud del Inventario */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2">
              <GraficaTendencia data={datosVentasPorDia} />
            </div>
            <div>
              <SaludInventario sucursalId={sucursalId} />
            </div>
          </div>

          {/* SECCIÓN 4: Ventas por Sucursal con Barra de Participación */}
          <div>
            <GraficaSucursales data={datosVentasPorSucursal} />
          </div>

          {/* SECCIÓN 5: Tabla de Detalle por Sucursal */}
          {resumen.ventas_por_sucursal && resumen.ventas_por_sucursal.length > 0 && (
            <div className="bg-white rounded-2xl shadow-sm border border-slate-200/80 p-6">
              <div className="mb-4">
                <h3 className="text-base font-bold text-slate-900 tracking-tight">
                  Detalle de Rendimiento por Sucursal
                </h3>
                <p className="text-xs text-slate-500">
                  Desglose de transacciones e importe total facturado
                </p>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs text-slate-600">
                  <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider text-[10px]">
                    <tr>
                      <th className="py-3 px-5 font-semibold rounded-l-xl">Sucursal</th>
                      <th className="py-3 px-5 font-semibold text-right">Cantidad de Ventas</th>
                      <th className="py-3 px-5 font-semibold text-right rounded-r-xl">Total Facturado</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {resumen.ventas_por_sucursal.map((s, idx) => (
                      <tr key={idx} className="hover:bg-slate-50/80 transition-colors">
                        <td className="py-3.5 px-5 font-semibold text-slate-800">{s.sucursal_nombre}</td>
                        <td className="py-3.5 px-5 text-right font-medium text-slate-600">
                          {s.cantidad_ventas} transacciones
                        </td>
                        <td className="py-3.5 px-5 text-right font-bold text-slate-900 text-sm">
                          {formatoMoneda.format(Number(s.total_ventas) || 0)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Bloque de Interpretación Breve */}
          {interpretaciones && interpretaciones.length > 0 && (
            <div className="bg-emerald-50/60 border border-emerald-200/70 rounded-2xl p-6">
              <div className="flex items-center gap-2 mb-2.5 text-emerald-800 font-bold text-sm">
                <TrendingUp className="w-4 h-4 text-emerald-700" />
                <span>Interpretación del Periodo</span>
              </div>
              <ul className="space-y-2 text-xs text-emerald-950 font-medium">
                {interpretaciones.map((linea, index) => (
                  <li key={index} className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-600 shrink-0" />
                    <span>{linea}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Explicación de los Agentes IA */}
          <div className="bg-sky-50/60 border border-sky-200/70 rounded-2xl p-6 flex items-start gap-3">
            <ShieldAlert className="w-5 h-5 text-sky-700 shrink-0 mt-0.5" />
            <div className="text-xs text-sky-950 space-y-1">
              <h4 className="font-bold text-sky-900 text-sm">Gobierno de Datos y Uso de Agentes IA</h4>
              <p>
                El asistente conversacional (Chatbot) y los agentes autónomos de Inventario y Comercial consultan
                exactamente los mismos datos presentados en este Dashboard mediante herramientas de solo lectura.
              </p>
              <p className="font-medium text-sky-800">
                Nota importante: Las sugerencias de reposición y estrategias comerciales emitidas por la IA deben ser
                validadas y autorizadas por el personal responsable antes de ejecutar cualquier acción en la operación.
              </p>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
