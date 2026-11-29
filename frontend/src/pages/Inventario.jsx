import React, { useEffect, useState } from 'react';
import {
  Boxes,
  Building2,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  X,
  SlidersHorizontal,
  Package,
} from 'lucide-react';
import {
  listarInventario,
  ajustarInventario,
  getSucursales,
} from '../api/cliente';

export default function Inventario() {
  // Datos
  const [inventario, setInventario] = useState([]);
  const [sucursales, setSucursales] = useState([]);

  // Filtros
  const [sucursalId, setSucursalId] = useState('');
  const [soloBajoMinimo, setSoloBajoMinimo] = useState(false);

  // Estados de carga y mensajes
  const [cargando, setCargando] = useState(true);
  const [errorGlobal, setErrorGlobal] = useState(null);
  const [mensajeExito, setMensajeExito] = useState(null);

  // Modal de Ajuste
  const [registroSeleccionado, setRegistroSeleccionado] = useState(null);
  const [cantidadNueva, setCantidadNueva] = useState('');
  const [motivo, setMotivo] = useState('');
  const [guardandoAjuste, setGuardandoAjuste] = useState(false);
  const [errorAjuste, setErrorAjuste] = useState(null);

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

  // Cargar listado de inventario según filtros
  const cargarInventario = async () => {
    setCargando(true);
    setErrorGlobal(null);
    try {
      const data = await listarInventario({
        sucursal_id: sucursalId ? Number(sucursalId) : undefined,
        bajo_minimo: soloBajoMinimo ? true : undefined,
      });
      setInventario(data || []);
    } catch (err) {
      setErrorGlobal(err.message || 'Error al consultar inventario');
    } finally {
      setCargando(false);
    }
  };

  useEffect(() => {
    cargarInventario();
  }, [sucursalId, soloBajoMinimo]);

  // Abrir modal de ajuste
  const abrirModalAjuste = (item) => {
    setErrorAjuste(null);
    setRegistroSeleccionado(item);
    setCantidadNueva(item.cantidad);
    setMotivo('');
  };

  // Guardar ajuste de inventario
  const handleGuardarAjuste = async (e) => {
    e.preventDefault();
    setErrorAjuste(null);

    const cant = Number(cantidadNueva);
    if (!Number.isInteger(cant) || cant < 0) {
      setErrorAjuste('La cantidad nueva debe ser un número entero mayor o igual a 0.');
      return;
    }

    if (!motivo.trim()) {
      setErrorAjuste('Debe especificar un motivo para el ajuste de inventario.');
      return;
    }

    setGuardandoAjuste(true);
    try {
      await ajustarInventario(registroSeleccionado.id, {
        cantidad_nueva: cant,
        motivo: motivo.trim(),
      });
      setMensajeExito(
        `Inventario de "${registroSeleccionado.producto_nombre}" ajustado a ${cant} unidades.`
      );
      setRegistroSeleccionado(null);
      await cargarInventario();
    } catch (err) {
      setErrorAjuste(err.message || 'Error al aplicar el ajuste de inventario');
    } finally {
      setGuardandoAjuste(false);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Encabezado */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Control de Inventario</h1>
          <p className="text-sm text-slate-500">Monitoreo de stock por sucursal, alertas de agotamiento y ajustes</p>
        </div>

        <button
          onClick={cargarInventario}
          disabled={cargando}
          className="flex items-center gap-1.5 px-3 py-2 bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-lg text-xs font-semibold shadow-sm transition-all"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${cargando ? 'animate-spin' : ''}`} />
          <span>Actualizar</span>
        </button>
      </div>

      {/* Alertas Globales */}
      {mensajeExito && (
        <div className="bg-emerald-50 border border-emerald-200 rounded-xl p-4 flex items-center justify-between gap-3 text-emerald-800">
          <div className="flex items-center gap-2 text-xs font-medium">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>{mensajeExito}</span>
          </div>
          <button onClick={() => setMensajeExito(null)} className="text-emerald-600 hover:text-emerald-800">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {errorGlobal && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-4 flex items-center justify-between gap-3 text-red-800">
          <div className="flex items-center gap-2 text-xs font-medium">
            <AlertCircle className="w-4 h-4 text-red-600 shrink-0" />
            <span>{errorGlobal}</span>
          </div>
          <button onClick={() => setErrorGlobal(null)} className="text-red-600 hover:text-red-800">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Barra de Filtros */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200/80 p-4">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-6">
            {/* Filtro Sucursal */}
            <div className="flex items-center gap-2">
              <Building2 className="w-4 h-4 text-slate-400" />
              <label className="text-xs font-medium text-slate-600">Sucursal:</label>
              <select
                value={sucursalId}
                onChange={(e) => setSucursalId(e.target.value)}
                className="bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-emerald-500"
              >
                <option value="">Todas las sucursales</option>
                {sucursales.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.nombre} ({s.ciudad})
                  </option>
                ))}
              </select>
            </div>

            {/* Checkbox Solo bajo mínimo */}
            <div className="flex items-center gap-2">
              <input
                type="checkbox"
                id="checkBajoMinimo"
                checked={soloBajoMinimo}
                onChange={(e) => setSoloBajoMinimo(e.target.checked)}
                className="w-4 h-4 text-emerald-600 rounded border-slate-300 focus:ring-emerald-500"
              />
              <label htmlFor="checkBajoMinimo" className="text-xs font-medium text-slate-700 cursor-pointer">
                Solo bajo mínimo (críticos)
              </label>
            </div>
          </div>

          <div className="text-xs text-slate-400">
            Registros encontrados: <span className="font-semibold text-slate-700">{inventario.length}</span>
          </div>
        </div>
      </div>

      {/* Tabla de Inventario */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200/80 overflow-hidden">
        {cargando && inventario.length === 0 ? (
          <div className="p-12 text-center text-slate-500">
            <RefreshCw className="w-8 h-8 mx-auto animate-spin text-emerald-600 mb-3" />
            <p className="text-sm font-medium">Cargando inventario...</p>
          </div>
        ) : inventario.length === 0 ? (
          <div className="p-12 text-center text-slate-500">
            <Boxes className="w-8 h-8 mx-auto text-slate-300 mb-2" />
            <p className="text-sm">No se encontraron productos en el inventario con los filtros aplicados.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-600">
              <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider text-[10px] border-b border-slate-200">
                <tr>
                  <th className="py-3 px-4 font-semibold">Producto</th>
                  <th className="py-3 px-4 font-semibold">SKU</th>
                  <th className="py-3 px-4 font-semibold">Sucursal</th>
                  <th className="py-3 px-4 font-semibold text-right">Cantidad</th>
                  <th className="py-3 px-4 font-semibold text-right">Stock Mínimo</th>
                  <th className="py-3 px-4 font-semibold text-center">Estado</th>
                  <th className="py-3 px-4 font-semibold text-center">Acciones</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {inventario.map((item) => {
                  // Reglas de Estado:
                  // - Agotado si cantidad = 0 (rojo fuerte)
                  // - Bajo mínimo si bajo_minimo es verdadero (naranja)
                  // - OK en otro caso (verde)
                  let estadoTexto = 'OK';
                  let estadoBadge = 'bg-emerald-100 text-emerald-800 border-emerald-200';

                  if (item.cantidad === 0) {
                    estadoTexto = 'Agotado';
                    estadoBadge = 'bg-rose-100 text-rose-800 font-bold border-rose-300';
                  } else if (item.bajo_minimo) {
                    estadoTexto = 'Bajo mínimo';
                    estadoBadge = 'bg-amber-100 text-amber-800 border-amber-200';
                  }

                  return (
                    <tr key={item.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-3 px-4 font-medium text-slate-900">{item.producto_nombre}</td>
                      <td className="py-3 px-4 text-slate-500 font-mono">{item.producto_sku}</td>
                      <td className="py-3 px-4 text-slate-700">{item.sucursal_nombre}</td>
                      <td className="py-3 px-4 text-right font-bold text-slate-900 text-sm">
                        {item.cantidad}
                      </td>
                      <td className="py-3 px-4 text-right text-slate-500">{item.stock_minimo}</td>
                      <td className="py-3 px-4 text-center">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold border ${estadoBadge}`}
                        >
                          {estadoTexto}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-center">
                        <button
                          onClick={() => abrirModalAjuste(item)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 text-[11px] font-medium text-emerald-700 bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 rounded-md transition-colors"
                        >
                          <SlidersHorizontal className="w-3 h-3" />
                          <span>Ajustar</span>
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Modal de Ajuste de Inventario */}
      {registroSeleccionado && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-xl border border-slate-200 w-full max-w-md overflow-hidden animate-fadeIn">
            {/* Header del Modal */}
            <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
              <div className="flex items-center gap-2">
                <SlidersHorizontal className="w-5 h-5 text-emerald-600" />
                <h3 className="font-bold text-slate-900 text-base">Ajuste de Inventario</h3>
              </div>
              <button
                onClick={() => setRegistroSeleccionado(null)}
                className="text-slate-400 hover:text-slate-600 rounded-lg p-1"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Formulario */}
            <form onSubmit={handleGuardarAjuste} className="p-6 space-y-4">
              {errorAjuste && (
                <div className="bg-rose-50 border border-rose-200 rounded-lg p-3 text-xs text-rose-800 flex items-start gap-2">
                  <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                  <span>{errorAjuste}</span>
                </div>
              )}

              {/* Datos de referencia del producto */}
              <div className="bg-slate-50 rounded-xl p-3 border border-slate-200/80 space-y-1 text-xs">
                <div>
                  <span className="font-semibold text-slate-700">Producto: </span>
                  <span className="text-slate-900 font-medium">{registroSeleccionado.producto_nombre}</span>
                </div>
                <div>
                  <span className="font-semibold text-slate-700">Sucursal: </span>
                  <span className="text-slate-800">{registroSeleccionado.sucursal_nombre}</span>
                </div>
                <div>
                  <span className="font-semibold text-slate-700">Stock actual en sistema: </span>
                  <span className="font-bold text-slate-900">{registroSeleccionado.cantidad} unidades</span>
                </div>
              </div>

              {/* Cantidad nueva */}
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Cantidad nueva (física contada) <span className="text-rose-500">*</span>
                </label>
                <input
                  type="number"
                  min="0"
                  step="1"
                  value={cantidadNueva}
                  onChange={(e) => setCantidadNueva(e.target.value)}
                  required
                  placeholder="Ej. 15"
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              {/* Motivo del ajuste */}
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Motivo del ajuste <span className="text-rose-500">*</span>
                </label>
                <textarea
                  rows="3"
                  maxLength="100"
                  value={motivo}
                  onChange={(e) => setMotivo(e.target.value)}
                  required
                  placeholder="Ej. Conteo físico periódico, merma o corrección de auditoría"
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500 resize-none"
                />
                <span className="text-[10px] text-slate-400 block text-right mt-1">
                  {motivo.length}/100 caracteres
                </span>
              </div>

              {/* Botones */}
              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setRegistroSeleccionado(null)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={guardandoAjuste}
                  className="px-5 py-2 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg shadow-sm transition-all disabled:opacity-50"
                >
                  {guardandoAjuste ? 'Guardando...' : 'Aplicar ajuste'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
