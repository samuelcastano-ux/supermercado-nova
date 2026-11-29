import React, { useEffect, useState } from 'react';
import {
  Plus,
  Ban,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  X,
  Trash2,
  ShoppingCart,
  Calendar,
  Building2,
  User,
  FileSpreadsheet,
} from 'lucide-react';
import {
  listarVentas,
  registrarVenta,
  anularVenta,
  getSucursales,
  listarProductos,
  listarClientes,
} from '../api/cliente';

// Formato de moneda COP
const formatearMoneda = (val) =>
  new Intl.NumberFormat('es-CO', {
    style: 'currency',
    currency: 'COP',
    maximumFractionDigits: 0,
  }).format(Number(val) || 0);

// Formatear fecha UTC del backend a hora Colombia America/Bogota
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

export default function Ventas() {
  // Datos principales
  const [ventas, setVentas] = useState([]);
  const [sucursales, setSucursales] = useState([]);
  const [productos, setProductos] = useState([]);
  const [clientes, setClientes] = useState([]);

  // Estados de interfaz
  const [cargando, setCargando] = useState(true);
  const [errorGlobal, setErrorGlobal] = useState(null);
  const [mensajeExito, setMensajeExito] = useState(null);

  // Modal de registro de venta
  const [modalAbierto, setModalAbierto] = useState(false);
  const [enviando, setEnviando] = useState(false);
  const [errorForm, setErrorForm] = useState(null);

  // Formulario de venta
  const [sucursalId, setSucursalId] = useState('');
  const [clienteId, setClienteId] = useState('');
  const [filasItems, setFilasItems] = useState([{ producto_id: '', cantidad: 1 }]);

  // Cargar datos iniciales
  const cargarVentas = async () => {
    setCargando(true);
    setErrorGlobal(null);
    try {
      const data = await listarVentas({ skip: 0, limit: 100 });
      setVentas(data || []);
    } catch (err) {
      setErrorGlobal(err.message || 'Error al cargar el listado de ventas');
    } finally {
      setCargando(false);
    }
  };

  // Exportar reporte de ventas de los últimos 30 días en CSV
  const handleExportarCsv = () => {
    const url = 'http://127.0.0.1:8000/reportes/ventas.csv';
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'reporte_ventas.csv');
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setMensajeExito('Descarga iniciada: reporte_ventas.csv de los últimos 30 días.');
  };

  const cargarCatalogos = async () => {
    try {
      const [sucs, prods, clis] = await Promise.all([
        getSucursales(),
        listarProductos({ skip: 0, limit: 500 }),
        listarClientes({ skip: 0, limit: 500 }),
      ]);
      setSucursales(sucs || []);
      setProductos((prods || []).filter((p) => p.activo !== false));
      setClientes((clis || []).filter((c) => c.activo !== false));
    } catch (err) {
      console.error('Error al cargar catálogos:', err);
    }
  };

  useEffect(() => {
    cargarVentas();
    cargarCatalogos();
  }, []);

  // Mapas auxiliares para nombres
  const sucursalesMap = Object.fromEntries(sucursales.map((s) => [s.id, s.nombre]));
  const clientesMap = Object.fromEntries(clientes.map((c) => [c.id, `${c.nombre} ${c.apellido || ''}`.trim()]));
  const productosMap = Object.fromEntries(productos.map((p) => [p.id, p]));

  // Operaciones de filas en formulario
  const agregarFila = () => {
    setFilasItems([...filasItems, { producto_id: '', cantidad: 1 }]);
  };

  const quitarFila = (index) => {
    if (filasItems.length <= 1) return;
    setFilasItems(filasItems.filter((_, i) => i !== index));
  };

  const cambiarFila = (index, campo, valor) => {
    const nuevasFilas = [...filasItems];
    nuevasFilas[index] = { ...nuevasFilas[index], [campo]: valor };
    setFilasItems(nuevasFilas);
  };

  // Calcular total estimado de referencia
  const calcularTotalEstimado = () => {
    let subtotal = 0;
    for (const item of filasItems) {
      const prod = productosMap[item.producto_id];
      const cant = Number(item.cantidad) || 0;
      if (prod && cant > 0) {
        subtotal += Number(prod.precio_venta) * cant;
      }
    }
    return subtotal;
  };

  // Anulación de venta
  const handleAnular = async (id) => {
    const confirmar = window.confirm(
      `¿Está seguro de que desea anular la Venta #${id}? Esta acción revertirá el inventario vendido.`
    );
    if (!confirmar) return;

    setErrorGlobal(null);
    setMensajeExito(null);
    try {
      await anularVenta(id);
      setMensajeExito(`Venta #${id} anulada exitosamente.`);
      await cargarVentas();
    } catch (err) {
      setErrorGlobal(err.message || `Error al anular la venta #${id}`);
    }
  };

  // Envío del formulario de registro de venta
  const handleRegistrar = async (e) => {
    e.preventDefault();
    setErrorForm(null);

    // Validaciones en cliente
    if (!sucursalId) {
      setErrorForm('Debe seleccionar una sucursal obligatoria.');
      return;
    }

    if (!filasItems || filasItems.length === 0) {
      setErrorForm('Debe incluir al menos un producto en la venta.');
      return;
    }

    const productosSeleccionados = new Set();
    const itemsLimpios = [];

    for (let i = 0; i < filasItems.length; i++) {
      const f = filasItems[i];
      if (!f.producto_id) {
        setErrorForm(`Fila ${i + 1}: Seleccione un producto.`);
        return;
      }
      const prodId = Number(f.producto_id);
      if (productosSeleccionados.has(prodId)) {
        setErrorForm(`El producto "${productosMap[prodId]?.nombre || prodId}" está repetido en más de una fila.`);
        return;
      }
      productosSeleccionados.add(prodId);

      const cant = Number(f.cantidad);
      if (!Number.isInteger(cant) || cant <= 0) {
        setErrorForm(`Fila ${i + 1}: La cantidad debe ser un número entero mayor que 0.`);
        return;
      }

      itemsLimpios.push({
        producto_id: prodId,
        cantidad: cant,
      });
    }

    setEnviando(true);
    try {
      const payload = {
        sucursal_id: Number(sucursalId),
        cliente_id: clienteId ? Number(clienteId) : null,
        items: itemsLimpios,
      };

      const ventaCreada = await registrarVenta(payload);
      setMensajeExito(`Venta #${ventaCreada.id} registrada con éxito.`);
      setModalAbierto(false);
      // Reiniciar formulario
      setSucursalId('');
      setClienteId('');
      setFilasItems([{ producto_id: '', cantidad: 1 }]);
      await cargarVentas();
    } catch (err) {
      setErrorForm(err.message || 'Error al procesar la venta');
    } finally {
      setEnviando(false);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Encabezado y botón de acción */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Gestión de Ventas</h1>
          <p className="text-sm text-slate-500">Historial de transacciones y registro de pedidos en caja</p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={cargarVentas}
            disabled={cargando}
            className="flex items-center gap-1.5 px-3 py-2 bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-lg text-xs font-semibold shadow-sm transition-all"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${cargando ? 'animate-spin' : ''}`} />
            <span>Actualizar</span>
          </button>

          <button
            onClick={handleExportarCsv}
            className="flex items-center gap-1.5 px-3 py-2 bg-white border border-slate-200 text-slate-700 hover:text-emerald-700 hover:bg-slate-50 rounded-lg text-xs font-semibold shadow-sm transition-all"
            title="Descargar reporte de ventas en CSV"
          >
            <FileSpreadsheet className="w-3.5 h-3.5 text-slate-600" />
            <span>Exportar CSV</span>
          </button>

          <button
            onClick={() => {
              setErrorForm(null);
              setModalAbierto(true);
            }}
            className="flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 rounded-lg text-xs font-semibold shadow-sm transition-all"
          >
            <Plus className="w-4 h-4" />
            <span>Registrar venta</span>
          </button>
        </div>
      </div>

      {/* Alertas globales de éxito o error */}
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

      {/* Tabla de Ventas */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200/80 overflow-hidden">
        <div className="p-4 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-sm font-bold text-slate-800">Listado de Ventas Recientes</h2>
          <span className="text-xs text-slate-400">Total mostradas: {ventas.length}</span>
        </div>

        {cargando && ventas.length === 0 ? (
          <div className="p-12 text-center text-slate-500">
            <RefreshCw className="w-8 h-8 mx-auto animate-spin text-emerald-600 mb-3" />
            <p className="text-sm font-medium">Cargando ventas...</p>
          </div>
        ) : ventas.length === 0 ? (
          <div className="p-12 text-center text-slate-500">
            <ShoppingCart className="w-8 h-8 mx-auto text-slate-300 mb-2" />
            <p className="text-sm">No hay ventas registradas en el sistema.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-600">
              <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider text-[10px] border-b border-slate-200">
                <tr>
                  <th className="py-3 px-4 font-semibold">Número</th>
                  <th className="py-3 px-4 font-semibold">Fecha (Colombia)</th>
                  <th className="py-3 px-4 font-semibold">Sucursal</th>
                  <th className="py-3 px-4 font-semibold">Cliente</th>
                  <th className="py-3 px-4 font-semibold text-right">Total</th>
                  <th className="py-3 px-4 font-semibold text-center">Estado</th>
                  <th className="py-3 px-4 font-semibold text-center">Acciones</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {ventas.map((v) => {
                  const esCompletada = v.estado === 'completada';
                  const nombreSucursal = sucursalesMap[v.sucursal_id] || `Sucursal #${v.sucursal_id}`;
                  const nombreCliente = v.cliente_id ? clientesMap[v.cliente_id] || `Cliente #${v.cliente_id}` : 'Sin cliente';

                  return (
                    <tr key={v.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-3 px-4 font-semibold text-slate-900">#{v.id}</td>
                      <td className="py-3 px-4 text-slate-600">{formatearFechaColombia(v.fecha)}</td>
                      <td className="py-3 px-4 font-medium text-slate-800">{nombreSucursal}</td>
                      <td className="py-3 px-4 text-slate-600">
                        {v.cliente_id ? (
                          <span className="font-medium text-slate-700">{nombreCliente}</span>
                        ) : (
                          <span className="text-slate-400 italic">Sin cliente</span>
                        )}
                      </td>
                      <td className="py-3 px-4 text-right font-bold text-slate-900">
                        {formatearMoneda(v.total)}
                      </td>
                      <td className="py-3 px-4 text-center">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold ${
                            esCompletada
                              ? 'bg-emerald-100 text-emerald-800'
                              : 'bg-rose-100 text-rose-800'
                          }`}
                        >
                          {v.estado}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-center">
                        {esCompletada ? (
                          <button
                            onClick={() => handleAnular(v.id)}
                            className="inline-flex items-center gap-1 px-2.5 py-1 text-[11px] font-medium text-rose-700 bg-rose-50 hover:bg-rose-100 border border-rose-200 rounded-md transition-colors"
                          >
                            <Ban className="w-3 h-3" />
                            <span>Anular</span>
                          </button>
                        ) : (
                          <span className="text-slate-300 text-[11px] italic">Sin acción</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Modal / Formulario de Registro de Venta */}
      {modalAbierto && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-xl border border-slate-200 w-full max-w-2xl max-h-[90vh] flex flex-col overflow-hidden animate-fadeIn">
            {/* Cabecera del Modal */}
            <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
              <div className="flex items-center gap-2">
                <ShoppingCart className="w-5 h-5 text-emerald-600" />
                <h3 className="font-bold text-slate-900 text-base">Registrar Nueva Venta</h3>
              </div>
              <button
                onClick={() => setModalAbierto(false)}
                className="text-slate-400 hover:text-slate-600 rounded-lg p-1"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Formulario */}
            <form onSubmit={handleRegistrar} className="flex-1 overflow-y-auto p-6 space-y-5">
              {errorForm && (
                <div className="bg-rose-50 border border-rose-200 rounded-lg p-3 text-xs text-rose-800 flex items-start gap-2">
                  <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                  <span>{errorForm}</span>
                </div>
              )}

              {/* Selector Sucursal y Cliente */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Sucursal <span className="text-rose-500">*</span>
                  </label>
                  <select
                    value={sucursalId}
                    onChange={(e) => setSucursalId(e.target.value)}
                    required
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  >
                    <option value="">Seleccione una sucursal...</option>
                    {sucursales.map((s) => (
                      <option key={s.id} value={s.id}>
                        {s.nombre} ({s.ciudad})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Cliente (Opcional)
                  </label>
                  <select
                    value={clienteId}
                    onChange={(e) => setClienteId(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  >
                    <option value="">Sin cliente (Consumidor final)</option>
                    {clientes.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.nombre} {c.apellido || ''} - {c.email}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Filas de Productos */}
              <div className="space-y-3 pt-2">
                <div className="flex items-center justify-between">
                  <label className="text-xs font-semibold text-slate-700 uppercase tracking-wider">
                    Productos a vender <span className="text-rose-500">*</span>
                  </label>
                  <button
                    type="button"
                    onClick={agregarFila}
                    className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 hover:text-emerald-800"
                  >
                    <Plus className="w-3.5 h-3.5" />
                    <span>Agregar producto</span>
                  </button>
                </div>

                <div className="space-y-2">
                  {filasItems.map((fila, index) => {
                    const prodSeleccionado = productosMap[fila.producto_id];
                    const subtotalFila =
                      prodSeleccionado && Number(fila.cantidad) > 0
                        ? Number(prodSeleccionado.precio_venta) * Number(fila.cantidad)
                        : 0;

                    return (
                      <div
                        key={index}
                        className="flex flex-col sm:flex-row items-center gap-2 p-2.5 bg-slate-50 border border-slate-200 rounded-lg"
                      >
                        {/* Selector de Producto */}
                        <div className="flex-1 w-full sm:w-auto">
                          <select
                            value={fila.producto_id}
                            onChange={(e) => cambiarFila(index, 'producto_id', e.target.value)}
                            required
                            className="w-full bg-white border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                          >
                            <option value="">Seleccione producto...</option>
                            {productos.map((p) => (
                              <option key={p.id} value={p.id}>
                                [{p.sku}] {p.nombre} - {formatearMoneda(p.precio_venta)}
                              </option>
                            ))}
                          </select>
                        </div>

                        {/* Cantidad */}
                        <div className="w-full sm:w-28 flex items-center gap-1">
                          <label className="text-[11px] text-slate-500 sm:hidden">Cant:</label>
                          <input
                            type="number"
                            min="1"
                            step="1"
                            value={fila.cantidad}
                            onChange={(e) => cambiarFila(index, 'cantidad', e.target.value)}
                            required
                            placeholder="Cant."
                            className="w-full bg-white border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                          />
                        </div>

                        {/* Subtotal estimado por fila */}
                        <div className="w-full sm:w-28 text-right text-xs font-semibold text-slate-700">
                          {formatearMoneda(subtotalFila)}
                        </div>

                        {/* Botón Quitar */}
                        <div className="w-full sm:w-auto text-right">
                          <button
                            type="button"
                            onClick={() => quitarFila(index)}
                            disabled={filasItems.length <= 1}
                            className="text-slate-400 hover:text-rose-600 p-1 disabled:opacity-30 disabled:hover:text-slate-400"
                            title="Quitar producto"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Total Estimado y Aclaración */}
              <div className="bg-slate-100 rounded-xl p-4 flex flex-col sm:flex-row items-center justify-between gap-3">
                <div className="text-xs text-slate-500">
                  <span className="font-semibold text-slate-700 block">Total estimado de referencia</span>
                  <span>El total definitivo y los inventarios finales los valida y calcula el servidor.</span>
                </div>
                <div className="text-xl font-bold text-slate-900">
                  {formatearMoneda(calcularTotalEstimado())}
                </div>
              </div>

              {/* Botones de acción del Modal */}
              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setModalAbierto(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={enviando}
                  className="px-5 py-2 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg shadow-sm transition-all disabled:opacity-50"
                >
                  {enviando ? 'Registrando...' : 'Confirmar venta'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
