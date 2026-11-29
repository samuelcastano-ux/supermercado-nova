import React, { useEffect, useState } from 'react';
import {
  Bot,
  Boxes,
  TrendingUp,
  Play,
  RefreshCw,
  AlertCircle,
  Lightbulb,
  CheckCircle,
  Calendar,
  Building2,
  Clock,
  Wrench,
} from 'lucide-react';
import {
  getSucursales,
  ejecutarAgenteInventario,
  ejecutarAgenteComercial,
  listarLogsAgentes,
} from '../api/cliente';

// Formatear fecha UTC del backend a zona horaria America/Bogota
const formatearFechaColombia = (fechaStr) => {
  if (!fechaStr) return '-';
  try {
    const isoUtc = fechaStr.endsWith('Z') ? fechaStr : `${fechaStr}Z`;
    const dateObj = new Date(isoUtc);
    return new Intl.DateTimeFormat('es-CO', {
      timeZone: 'America/Bogota',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false,
    }).format(dateObj);
  } catch {
    return fechaStr;
  }
};

/**
 * Convierte texto enriquecido simple sin librerías:
 * - Líneas que empiezan con "###" se muestran como título pequeño en negrita.
 * - Texto entre dobles asteriscos (**así**) se muestra en negrita.
 * - Líneas que empiezan con "* " o "- " se muestran como elementos de lista.
 * - Líneas "---" se muestran como separador horizontal.
 * - Los demás saltos de línea se respetan.
 */
function formatearTextoResumen(texto) {
  if (!texto) return null;

  // Renderizar fragmentos con **texto** en negrita dentro de una línea
  const parsearNegrita = (lineaTexto) => {
    const partes = lineaTexto.split(/(\*\*.*?\*\*)/g);
    return partes.map((parte, i) => {
      if (parte.startsWith('**') && parte.endsWith('**')) {
        return (
          <strong key={i} className="font-bold text-slate-900">
            {parte.slice(2, -2)}
          </strong>
        );
      }
      return parte;
    });
  };

  const lineas = texto.split('\n');
  return (
    <div className="space-y-1.5">
      {lineas.map((linea, idx) => {
        const trimmed = linea.trim();

        // 1. Líneas que son separador "---"
        if (trimmed === '---') {
          return <hr key={idx} className="my-2 border-slate-200" />;
        }

        // 2. Líneas con "###" (título pequeño en negrita)
        if (trimmed.startsWith('###')) {
          const contenidoTitulo = trimmed.replace(/^###\s*/, '');
          return (
            <h5 key={idx} className="font-bold text-slate-900 text-xs mt-2 mb-1">
              {parsearNegrita(contenidoTitulo)}
            </h5>
          );
        }

        // 3. Líneas de lista ("* " o "- ")
        if (trimmed.startsWith('* ') || trimmed.startsWith('- ')) {
          const contenidoItem = trimmed.slice(2);
          return (
            <div key={idx} className="flex items-start gap-2 pl-2">
              <span className="w-1.5 h-1.5 rounded-full bg-slate-500 shrink-0 mt-1.5" />
              <span className="flex-1">{parsearNegrita(contenidoItem)}</span>
            </div>
          );
        }

        // 4. Línea vacía
        if (!trimmed) {
          return <div key={idx} className="h-1" />;
        }

        // 5. Línea de párrafo normal
        return (
          <p key={idx} className="leading-relaxed">
            {parsearNegrita(linea)}
          </p>
        );
      })}
    </div>
  );
}

export default function Agentes() {
  const [sucursales, setSucursales] = useState([]);
  const [logs, setLogs] = useState([]);
  const [cargandoLogs, setCargandoLogs] = useState(false);

  // Estado Agente Inventario
  const [sucursalInv, setSucursalInv] = useState('');
  const [corriendoInv, setCorriendoInv] = useState(false);
  const [resultadoInv, setResultadoInv] = useState(null);
  const [errorInv, setErrorInv] = useState(null);

  // Estado Agente Comercial
  const [desdeCom, setDesdeCom] = useState('2026-10-28');
  const [hastaCom, setHastaCom] = useState('2026-11-26');
  const [sucursalCom, setSucursalCom] = useState('');
  const [corriendoCom, setCorriendoCom] = useState(false);
  const [resultadoCom, setResultadoCom] = useState(null);
  const [errorCom, setErrorCom] = useState(null);

  const cargarCatalogosYLogs = async () => {
    try {
      const sucs = await getSucursales();
      setSucursales(sucs || []);
    } catch (err) {
      console.error('Error al cargar sucursales:', err);
    }
    await cargarLogs();
  };

  const cargarLogs = async () => {
    setCargandoLogs(true);
    try {
      const data = await listarLogsAgentes(20);
      setLogs(data || []);
    } catch (err) {
      console.error('Error al cargar historial de agentes:', err);
    } finally {
      setCargandoLogs(false);
    }
  };

  useEffect(() => {
    cargarCatalogosYLogs();
  }, []);

  // Ejecutar Agente Inventario
  const handleEjecutarInventario = async (e) => {
    e.preventDefault();
    setCorriendoInv(true);
    setErrorInv(null);
    try {
      const resp = await ejecutarAgenteInventario(sucursalInv ? Number(sucursalInv) : null);
      setResultadoInv(resp);
      await cargarLogs();
    } catch (err) {
      setErrorInv(err.message || 'Error al ejecutar el agente de inventario');
    } finally {
      setCorriendoInv(false);
    }
  };

  // Ejecutar Agente Comercial
  const handleEjecutarComercial = async (e) => {
    e.preventDefault();
    setCorriendoCom(true);
    setErrorCom(null);
    try {
      const resp = await ejecutarAgenteComercial({
        desde: desdeCom,
        hasta: hastaCom,
        sucursal_id: sucursalCom ? Number(sucursalCom) : null,
      });
      setResultadoCom(resp);
      await cargarLogs();
    } catch (err) {
      setErrorCom(err.message || 'Error al ejecutar el agente comercial');
    } finally {
      setCorriendoCom(false);
    }
  };

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* Encabezado */}
      <div>
        <div className="flex items-center gap-2">
          <Bot className="w-6 h-6 text-emerald-600" />
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
            Agentes Inteligentes
          </h1>
        </div>
        <p className="text-sm text-slate-500 mt-0.5">
          Análisis automatizado de inventario y ventas
        </p>
      </div>

      {/* Cuadrícula de Dos Agentes (uno al lado del otro en pantallas grandes) */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
        {/* AGENTE DE INVENTARIO */}
        <div className="bg-white rounded-2xl shadow-sm border border-slate-200/80 p-6 space-y-5">
          <div className="flex items-center gap-3 pb-3 border-b border-slate-100">
            <div className="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <Boxes className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900">Agente de Inventario</h2>
              <p className="text-xs text-slate-500">
                Auditoría de quiebres de stock, criticidad y sugerencias de reposición
              </p>
            </div>
          </div>

          <form onSubmit={handleEjecutarInventario} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Sucursal a evaluar
              </label>
              <select
                value={sucursalInv}
                onChange={(e) => setSucursalInv(e.target.value)}
                disabled={corriendoInv}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
              >
                <option value="">Todas las sucursales</option>
                {sucursales.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.nombre} ({s.ciudad})
                  </option>
                ))}
              </select>
            </div>

            <button
              type="submit"
              disabled={corriendoInv}
              className="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-semibold py-2.5 px-4 rounded-xl text-xs shadow-sm transition-all flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {corriendoInv ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Analizando datos...</span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 fill-current" />
                  <span>Ejecutar análisis</span>
                </>
              )}
            </button>
          </form>

          {errorInv && (
            <div className="bg-rose-50 border border-rose-200 text-rose-800 rounded-xl p-3 text-xs flex items-start gap-2">
              <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
              <span>{errorInv}</span>
            </div>
          )}

          {/* Resultado Agente Inventario */}
          {resultadoInv && (
            <div className="pt-4 border-t border-slate-100 space-y-4 animate-fadeIn">
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-50 text-amber-800 border border-amber-200">
                Generado por IA: requiere validación humana
              </span>

              {/* Resumen con formato de texto enriquecido */}
              <div className="bg-slate-50 rounded-xl p-4 text-xs text-slate-800 border border-slate-200/70">
                <span className="font-bold text-slate-900 block mb-2">Diagnóstico:</span>
                {formatearTextoResumen(resultadoInv.resumen)}
              </div>

              {/* Hallazgos */}
              {resultadoInv.hallazgos && resultadoInv.hallazgos.length > 0 && (
                <div className="space-y-1.5">
                  <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider">
                    Hallazgos Clave ({resultadoInv.hallazgos.length})
                  </h4>
                  <ul className="space-y-1 text-xs text-slate-600">
                    {resultadoInv.hallazgos.map((h, i) => (
                      <li key={i} className="flex items-start gap-2">
                        <span className="w-1.5 h-1.5 rounded-full bg-emerald-600 shrink-0 mt-1.5" />
                        <span>{h}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Recomendaciones con ícono */}
              {resultadoInv.recomendaciones && resultadoInv.recomendaciones.length > 0 && (
                <div className="space-y-2">
                  <h4 className="text-xs font-bold text-emerald-800 uppercase tracking-wider flex items-center gap-1.5">
                    <Lightbulb className="w-3.5 h-3.5 text-emerald-600" />
                    <span>Recomendaciones Operativas</span>
                  </h4>
                  <div className="space-y-1.5">
                    {resultadoInv.recomendaciones.map((rec, i) => (
                      <div
                        key={i}
                        className="bg-emerald-50/60 border border-emerald-200 rounded-xl p-2.5 text-xs text-emerald-950 flex items-start gap-2"
                      >
                        <CheckCircle className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                        <span>{rec}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Tools Usadas */}
              {resultadoInv.tools_usadas && resultadoInv.tools_usadas.length > 0 && (
                <div className="text-[11px] text-slate-400 flex items-center gap-1.5 pt-2 border-t border-slate-100">
                  <Wrench className="w-3 h-3 text-slate-400" />
                  <span>Herramientas consultadas: {resultadoInv.tools_usadas.join(', ')}</span>
                </div>
              )}
            </div>
          )}
        </div>

        {/* AGENTE COMERCIAL */}
        <div className="bg-white rounded-2xl shadow-sm border border-slate-200/80 p-6 space-y-5">
          <div className="flex items-center gap-3 pb-3 border-b border-slate-100">
            <div className="w-10 h-10 rounded-xl bg-sky-50 text-sky-600 flex items-center justify-center">
              <TrendingUp className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900">Agente Comercial</h2>
              <p className="text-xs text-slate-500">
                Tendencias de venta, productos lentos y estrategias de rotación
              </p>
            </div>
          </div>

          <form onSubmit={handleEjecutarComercial} className="space-y-4">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Desde
                </label>
                <input
                  type="date"
                  value={desdeCom}
                  onChange={(e) => setDesdeCom(e.target.value)}
                  disabled={corriendoCom}
                  className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Hasta
                </label>
                <input
                  type="date"
                  value={hastaCom}
                  onChange={(e) => setHastaCom(e.target.value)}
                  disabled={corriendoCom}
                  className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Sucursal
              </label>
              <select
                value={sucursalCom}
                onChange={(e) => setSucursalCom(e.target.value)}
                disabled={corriendoCom}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
              >
                <option value="">Todas las sucursales</option>
                {sucursales.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.nombre} ({s.ciudad})
                  </option>
                ))}
              </select>
            </div>

            <button
              type="submit"
              disabled={corriendoCom}
              className="w-full bg-sky-600 hover:bg-sky-700 text-white font-semibold py-2.5 px-4 rounded-xl text-xs shadow-sm transition-all flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {corriendoCom ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Analizando datos...</span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 fill-current" />
                  <span>Ejecutar análisis</span>
                </>
              )}
            </button>
          </form>

          {errorCom && (
            <div className="bg-rose-50 border border-rose-200 text-rose-800 rounded-xl p-3 text-xs flex items-start gap-2">
              <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
              <span>{errorCom}</span>
            </div>
          )}

          {/* Resultado Agente Comercial */}
          {resultadoCom && (
            <div className="pt-4 border-t border-slate-100 space-y-4 animate-fadeIn">
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-50 text-amber-800 border border-amber-200">
                Generado por IA: requiere validación humana
              </span>

              {/* Resumen con formato de texto enriquecido */}
              <div className="bg-slate-50 rounded-xl p-4 text-xs text-slate-800 border border-slate-200/70">
                <span className="font-bold text-slate-900 block mb-2">Diagnóstico Comercial:</span>
                {formatearTextoResumen(resultadoCom.resumen)}
              </div>

              {/* Hallazgos */}
              {resultadoCom.hallazgos && resultadoCom.hallazgos.length > 0 && (
                <div className="space-y-1.5">
                  <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider">
                    Hallazgos Comerciales ({resultadoCom.hallazgos.length})
                  </h4>
                  <ul className="space-y-1 text-xs text-slate-600">
                    {resultadoCom.hallazgos.map((h, i) => (
                      <li key={i} className="flex items-start gap-2">
                        <span className="w-1.5 h-1.5 rounded-full bg-sky-600 shrink-0 mt-1.5" />
                        <span>{h}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Recomendaciones con ícono */}
              {resultadoCom.recomendaciones && resultadoCom.recomendaciones.length > 0 && (
                <div className="space-y-2">
                  <h4 className="text-xs font-bold text-sky-800 uppercase tracking-wider flex items-center gap-1.5">
                    <Lightbulb className="w-3.5 h-3.5 text-sky-600" />
                    <span>Estrategias Sugeridas</span>
                  </h4>
                  <div className="space-y-1.5">
                    {resultadoCom.recomendaciones.map((rec, i) => (
                      <div
                        key={i}
                        className="bg-sky-50/60 border border-sky-200 rounded-xl p-2.5 text-xs text-sky-950 flex items-start gap-2"
                      >
                        <CheckCircle className="w-4 h-4 text-sky-600 shrink-0 mt-0.5" />
                        <span>{rec}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Tools Usadas */}
              {resultadoCom.tools_usadas && resultadoCom.tools_usadas.length > 0 && (
                <div className="text-[11px] text-slate-400 flex items-center gap-1.5 pt-2 border-t border-slate-100">
                  <Wrench className="w-3 h-3 text-slate-400" />
                  <span>Herramientas consultadas: {resultadoCom.tools_usadas.join(', ')}</span>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Historial de Ejecuciones (al final de la página) */}
      <div className="bg-white rounded-2xl shadow-sm border border-slate-200/80 p-6 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Clock className="w-5 h-5 text-slate-600" />
            <h3 className="text-base font-bold text-slate-900 tracking-tight">
              Historial de Auditoría de Agentes
            </h3>
          </div>
          <button
            onClick={cargarLogs}
            disabled={cargandoLogs}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-200 rounded-xl text-xs font-semibold transition-all disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${cargandoLogs ? 'animate-spin' : ''}`} />
            <span>Actualizar</span>
          </button>
        </div>

        {logs.length === 0 ? (
          <p className="text-xs text-slate-400 italic py-4 text-center">
            No hay registros de ejecuciones previas de agentes.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-600">
              <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider text-[10px] border-b border-slate-200">
                <tr>
                  <th className="py-3 px-4 font-semibold">Agente</th>
                  <th className="py-3 px-4 font-semibold">Fecha (Colombia)</th>
                  <th className="py-3 px-4 font-semibold">Parámetros de Consulta</th>
                  <th className="py-3 px-4 font-semibold">Resumen</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {logs.map((log) => (
                  <tr key={log.id} className="hover:bg-slate-50/80 transition-colors">
                    <td className="py-3 px-4">
                      <span
                        className={`inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold ${
                          log.agente === 'inventario'
                            ? 'bg-emerald-100 text-emerald-800'
                            : 'bg-sky-100 text-sky-800'
                        }`}
                      >
                        {log.agente}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-slate-500 whitespace-nowrap">
                      {formatearFechaColombia(log.fecha)}
                    </td>
                    <td className="py-3 px-4 font-mono text-[11px] text-slate-700">
                      {log.consulta}
                    </td>
                    <td className="py-3 px-4 text-slate-600 max-w-md truncate">
                      {log.resumen_respuesta}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
