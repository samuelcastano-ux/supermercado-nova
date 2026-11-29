import React, { useEffect, useState } from 'react';
import {
  ClipboardList,
  Plus,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  X,
  Trash2,
  Check,
  Ban,
  Building2,
  Truck,
  Calendar,
} from 'lucide-react';
import {
  listarPedidos,
  crearPedido,
  recibirPedido,
  cancelarPedido,
  getSucursales,
  listarProveedores,
  listarProductos,
} from '../api/cliente';

const formatearFechaColombia = (fechaStr, soloFecha = false) => {
  if (!fechaStr) return '-';
  try {
    const isoUtc = fechaStr.endsWith('Z') ? fechaStr : `${fechaStr}Z`;
    const dateObj = new Date(isoUtc);
    const opciones = {
      timeZone: 'America/Bogota',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      ...(soloFecha
        ? {}
        : { hour: '2-digit', minute: '2-digit', hour12: false }),
    };
    return new Intl.DateTimeFormat('es-CO', opciones).format(dateObj);
  } catch {
    return fechaStr;
  }
};

export default function Pedidos() {
  const [pedidos, setPedidos] = useState([]);
  const [sucursales, setSucursales] = useState([]);
  const [proveedores, setProveedores] = useState([]);
  const [productos, setProductos] = useState([]);

  const [cargando, setCargando] = useState(true);
  const [errorGlobal, setErrorGlobal] = useState(null);
  const [mensajeExito, setMensajeExito] = useState(null);

  // Modal Nuevo Pedido
  const [modalNuevoAbierto, setModalNuevoAbierto] = useState(false);
  const [guardandoPedido, setGuardandoPedido] = useState(false);
  const [errorNuevoPedido, setErrorNuevoPedido] = useState(null);

  const [proveedorId, setProveedorId] = useState('');
  const [sucursalId, setSucursalId] = useState('');
  const [fechaEsperada, setFechaEsperada] = useState('');
  const [filasItems, setFilasItems] = useState([{ producto_id: '', cantidad: 1 }]);

  // Modal Recibir Pedido
  const [modalRecibirAbierto, setModalRecibirAbierto] = useState(false);
  const [pedidoParaRecibir, setPedidoParaRecibir] = useState(null);
  const [fechaEntregaReal, setFechaEntregaReal] = useState('');
  const [guardandoRecibir, setGuardandoRecibir] = useState(false);
  const [errorRecibir, setErrorRecibir] = useState(null);

  const cargarDatos = async () => {
    setCargando(true);
    setErrorGlobal(null);
    try {
      const [peds, sucs, provs, prods] = await Promise.all([
        listarPedidos({ skip: 0, limit: 500 }),
        getSucursales({ skip: 0, limit: 100 }),
        listarProveedores({ skip: 0, limit: 500 }),
        listarProductos({ skip: 0, limit: 500 }),
      ]);
      setPedidos(peds || []);
      setSucursales(sucs || []);
      setProveedores((provs || []).filter((p) => p.activo !== false));
      setProductos((prods || []).filter((p) => p.activo !== false));
    } catch (err) {
      setErrorGlobal(err.message || 'Error al cargar pedidos');
    } finally {
      setCargando(false);
    }
  };

  useEffect(() => {
    cargarDatos();
  }, []);

  const sucursalesMap = Object.fromEntries(sucursales.map((s) => [s.id, s.nombre]));
  const proveedoresMap = Object.fromEntries(proveedores.map((p) => [p.id, p.nombre]));
  const productosMap = Object.fromEntries(productos.map((p) => [p.id, p]));

  // Productos filtrados según el proveedor seleccionado
  const productosDelProveedor = proveedorId
    ? productos.filter((p) => String(p.proveedor_id) === String(proveedorId))
    : [];

  const hoyLocalString = () => {
    const now = new Date();
    const anio = now.getFullYear();
    const mes = String(now.getMonth() + 1).padStart(2, '0');
    const dia = String(now.getDate()).padStart(2, '0');
    return `${anio}-${mes}-${dia}`;
  };

  const abrirModalNuevo = () => {
    setProveedorId(proveedores[0]?.id ? String(proveedores[0].id) : '');
    setSucursalId(sucursales[0]?.id ? String(sucursales[0].id) : '');
    setFechaEsperada(hoyLocalString());
    setFilasItems([{ producto_id: '', cantidad: 1 }]);
    setErrorNuevoPedido(null);
    setModalNuevoAbierto(true);
  };

  const agregarFila = () => {
    setFilasItems([...filasItems, { producto_id: '', cantidad: 1 }]);
  };

  const quitarFila = (index) => {
    if (filasItems.length <= 1) return;
    setFilasItems(filasItems.filter((_, i) => i !== index));
  };

  const cambiarFila = (index, campo, valor) => {
    const nuevas = [...filasItems];
    nuevas[index] = { ...nuevas[index], [campo]: valor };
    setFilasItems(nuevas);
  };

  const handleCrearPedido = async (e) => {
    e.preventDefault();
    setErrorNuevoPedido(null);

    if (!proveedorId) {
      setErrorNuevoPedido('Seleccione un proveedor.');
      return;
    }
    if (!sucursalId) {
      setErrorNuevoPedido('Seleccione una sucursal destino.');
      return;
    }

    const hoy = hoyLocalString();
    if (fechaEsperada < hoy) {
      setErrorNuevoPedido('La fecha esperada no puede ser anterior a hoy.');
      return;
    }

    if (!filasItems || filasItems.length === 0) {
      setErrorNuevoPedido('Debe incluir al menos una línea de producto.');
      return;
    }

    const prodsSet = new Set();
    const itemsLimpios = [];

    for (let i = 0; i < filasItems.length; i++) {
      const fila = filasItems[i];
      if (!fila.producto_id) {
        setErrorNuevoPedido(`Línea ${i + 1}: Debe seleccionar un producto.`);
        return;
      }
      const pId = Number(fila.producto_id);
      if (prodsSet.has(pId)) {
        setErrorNuevoPedido(`El producto está repetido en varias líneas.`);
        return;
      }
      prodsSet.add(pId);

      const cant = Number(fila.cantidad);
      if (!Number.isInteger(cant) || cant <= 0) {
        setErrorNuevoPedido(`Línea ${i + 1}: La cantidad debe ser un entero mayor a 0.`);
        return;
      }

      itemsLimpios.push({
        producto_id: pId,
        cantidad: cant,
      });
    }

    setGuardandoPedido(true);
    try {
      const payload = {
        proveedor_id: Number(proveedorId),
        sucursal_id: Number(sucursalId),
        fecha_esperada: `${fechaEsperada}T12:00:00Z`,
        items: itemsLimpios,
      };

      const creado = await crearPedido(payload);
      setMensajeExito(`Pedido #${creado.id} creado con éxito.`);
      setModalNuevoAbierto(false);
      await cargarDatos();
    } catch (err) {
      setErrorNuevoPedido(err.message || 'Error al crear el pedido');
    } finally {
      setGuardandoPedido(false);
    }
  };

  const abrirModalRecibir = (pedido) => {
    setPedidoParaRecibir(pedido);
    setFechaEntregaReal(hoyLocalString());
    setErrorRecibir(null);
    setModalRecibirAbierto(true);
  };

  const handleConfirmarRecibir = async (e) => {
    e.preventDefault();
    setErrorRecibir(null);

    const hoy = hoyLocalString();
    if (fechaEntregaReal > hoy) {
      setErrorRecibir('La fecha de entrega real no puede ser una fecha futura.');
      return;
    }

    setGuardandoRecibir(true);
    try {
      const payload = {
        fecha_entrega_real: `${fechaEntregaReal}T12:00:00Z`,
      };
      await recibirPedido(pedidoParaRecibir.id, payload);
      setMensajeExito(`Pedido #${pedidoParaRecibir.id} recibido y stock actualizado en inventario.`);
      setModalRecibirAbierto(false);
      await cargarDatos();
    } catch (err) {
      setErrorRecibir(err.message || 'Error al recibir el pedido');
    } finally {
      setGuardandoRecibir(false);
    }
  };

  const handleCancelar = async (pedido) => {
    const confirmar = window.confirm(
      `¿Está seguro de cancelar el Pedido #${pedido.id}?`
    );
    if (!confirmar) return;

    setErrorGlobal(null);
    setMensajeExito(null);
    try {
      await cancelarPedido(pedido.id);
      setMensajeExito(`Pedido #${pedido.id} cancelado exitosamente.`);
      await cargarDatos();
    } catch (err) {
      setErrorGlobal(err.message || `Error al cancelar el pedido #${pedido.id}`);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Encabezado */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Pedidos a Proveedores</h1>
          <p className="text-sm text-slate-500">Órdenes de compra, recepción de mercancía y reposición</p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={cargarDatos}
            disabled={cargando}
            className="flex items-center gap-1.5 px-3 py-2 bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-lg text-xs font-semibold shadow-sm transition-all"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${cargando ? 'animate-spin' : ''}`} />
            <span>Actualizar</span>
          </button>

          <button
            onClick={abrirModalNuevo}
            className="flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 rounded-lg text-xs font-semibold shadow-sm transition-all"
          >
            <Plus className="w-4 h-4" />
            <span>Nuevo pedido</span>
          </button>
        </div>
      </div>

      {/* Alertas */}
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
        <div className="bg-rose-50 border border-rose-200 rounded-xl p-4 flex items-center justify-between gap-3 text-red-800">
          <div className="flex items-center gap-2 text-xs font-medium">
            <AlertCircle className="w-4 h-4 text-red-600 shrink-0" />
            <span>{errorGlobal}</span>
          </div>
          <button onClick={() => setErrorGlobal(null)} className="text-red-600 hover:text-red-800">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Tabla de Pedidos */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200/80 overflow-hidden">
        <div className="p-4 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-sm font-bold text-slate-800">Órdenes de Compra</h2>
          <span className="text-xs text-slate-400">Total: {pedidos.length}</span>
        </div>

        {cargando && pedidos.length === 0 ? (
          <div className="p-12 text-center text-slate-500">
            <RefreshCw className="w-8 h-8 mx-auto animate-spin text-emerald-600 mb-3" />
            <p className="text-sm font-medium">Cargando órdenes...</p>
          </div>
        ) : pedidos.length === 0 ? (
          <div className="p-12 text-center text-slate-500">
            <ClipboardList className="w-8 h-8 mx-auto text-slate-300 mb-2" />
            <p className="text-sm">No hay pedidos a proveedores registrados.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-600">
              <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider text-[10px] border-b border-slate-200">
                <tr>
                  <th className="py-3 px-4 font-semibold">Número</th>
                  <th className="py-3 px-4 font-semibold">Proveedor</th>
                  <th className="py-3 px-4 font-semibold">Sucursal</th>
                  <th className="py-3 px-4 font-semibold">Fecha Pedido</th>
                  <th className="py-3 px-4 font-semibold">Fecha Esperada</th>
                  <th className="py-3 px-4 font-semibold">Entrega Real</th>
                  <th className="py-3 px-4 font-semibold text-center">Estado</th>
                  <th className="py-3 px-4 font-semibold text-center">Acciones</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {pedidos.map((p) => {
                  const nombreProv = proveedoresMap[p.proveedor_id] || `#${p.proveedor_id}`;
                  const nombreSuc = sucursalesMap[p.sucursal_id] || `#${p.sucursal_id}`;
                  const esPendiente = p.estado === 'pendiente';

                  let badgeColor = 'bg-slate-100 text-slate-700';
                  if (p.estado === 'pendiente') badgeColor = 'bg-amber-100 text-amber-800 border-amber-200';
                  if (p.estado === 'recibido') badgeColor = 'bg-emerald-100 text-emerald-800 border-emerald-200';
                  if (p.estado === 'cancelado') badgeColor = 'bg-rose-100 text-rose-800 border-rose-200';

                  return (
                    <tr key={p.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-3 px-4 font-semibold text-slate-900">#{p.id}</td>
                      <td className="py-3 px-4 font-medium text-slate-800">{nombreProv}</td>
                      <td className="py-3 px-4 text-slate-700">{nombreSuc}</td>
                      <td className="py-3 px-4 text-slate-500">{formatearFechaColombia(p.fecha_pedido)}</td>
                      <td className="py-3 px-4 text-slate-700 font-medium">
                        {formatearFechaColombia(p.fecha_esperada, true)}
                      </td>
                      <td className="py-3 px-4 text-slate-500">
                        {p.fecha_entrega_real ? formatearFechaColombia(p.fecha_entrega_real, true) : '-'}
                      </td>
                      <td className="py-3 px-4 text-center">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold border ${badgeColor}`}
                        >
                          {p.estado}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-center">
                        {esPendiente ? (
                          <div className="inline-flex items-center gap-1.5">
                            <button
                              onClick={() => abrirModalRecibir(p)}
                              className="inline-flex items-center gap-1 px-2.5 py-1 text-[11px] font-medium text-emerald-700 bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 rounded-md transition-colors"
                              title="Marcar como recibido"
                            >
                              <Check className="w-3 h-3" />
                              <span>Recibir</span>
                            </button>
                            <button
                              onClick={() => handleCancelar(p)}
                              className="inline-flex items-center gap-1 px-2.5 py-1 text-[11px] font-medium text-rose-700 bg-rose-50 hover:bg-rose-100 border border-rose-200 rounded-md transition-colors"
                              title="Cancelar pedido"
                            >
                              <Ban className="w-3 h-3" />
                              <span>Cancelar</span>
                            </button>
                          </div>
                        ) : (
                          <span className="text-slate-300 text-[11px] italic">Finalizado</span>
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

      {/* Modal Nuevo Pedido */}
      {modalNuevoAbierto && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-xl border border-slate-200 w-full max-w-2xl max-h-[90vh] flex flex-col overflow-hidden animate-fadeIn">
            <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
              <div className="flex items-center gap-2">
                <ClipboardList className="w-5 h-5 text-emerald-600" />
                <h3 className="font-bold text-slate-900 text-base">Crear Pedido a Proveedor</h3>
              </div>
              <button
                onClick={() => setModalNuevoAbierto(false)}
                className="text-slate-400 hover:text-slate-600 rounded-lg p-1"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCrearPedido} className="flex-1 overflow-y-auto p-6 space-y-5">
              {errorNuevoPedido && (
                <div className="bg-rose-50 border border-rose-200 rounded-lg p-3 text-xs text-rose-800 flex items-start gap-2">
                  <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                  <span>{errorNuevoPedido}</span>
                </div>
              )}

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Proveedor <span className="text-rose-500">*</span>
                  </label>
                  <select
                    value={proveedorId}
                    onChange={(e) => {
                      setProveedorId(e.target.value);
                      // Reiniciar productos al cambiar de proveedor
                      setFilasItems([{ producto_id: '', cantidad: 1 }]);
                    }}
                    required
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  >
                    <option value="">Seleccione proveedor...</option>
                    {proveedores.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.nombre}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Sucursal Destino <span className="text-rose-500">*</span>
                  </label>
                  <select
                    value={sucursalId}
                    onChange={(e) => setSucursalId(e.target.value)}
                    required
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  >
                    <option value="">Seleccione sucursal...</option>
                    {sucursales.map((s) => (
                      <option key={s.id} value={s.id}>
                        {s.nombre} ({s.ciudad})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Fecha Esperada <span className="text-rose-500">*</span>
                  </label>
                  <input
                    type="date"
                    min={hoyLocalString()}
                    value={fechaEsperada}
                    onChange={(e) => setFechaEsperada(e.target.value)}
                    required
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>
              </div>

              {/* Líneas de productos */}
              <div className="space-y-3 pt-2">
                <div className="flex items-center justify-between">
                  <label className="text-xs font-semibold text-slate-700 uppercase tracking-wider">
                    Líneas de producto ({productosDelProveedor.length} disponibles para este proveedor)
                  </label>
                  <button
                    type="button"
                    onClick={agregarFila}
                    disabled={!proveedorId || productosDelProveedor.length === 0}
                    className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 hover:text-emerald-800 disabled:opacity-40"
                  >
                    <Plus className="w-3.5 h-3.5" />
                    <span>Agregar línea</span>
                  </button>
                </div>

                {!proveedorId ? (
                  <p className="text-xs text-slate-400 italic">Seleccione primero un proveedor para elegir sus productos.</p>
                ) : productosDelProveedor.length === 0 ? (
                  <p className="text-xs text-rose-500">Este proveedor no tiene productos asociados en el catálogo.</p>
                ) : (
                  <div className="space-y-2">
                    {filasItems.map((fila, index) => (
                      <div
                        key={index}
                        className="flex items-center gap-2 p-2 bg-slate-50 border border-slate-200 rounded-lg"
                      >
                        <div className="flex-1">
                          <select
                            value={fila.producto_id}
                            onChange={(e) => cambiarFila(index, 'producto_id', e.target.value)}
                            required
                            className="w-full bg-white border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                          >
                            <option value="">Seleccione producto...</option>
                            {productosDelProveedor.map((prod) => (
                              <option key={prod.id} value={prod.id}>
                                [{prod.sku}] {prod.nombre} (Stock mín: {prod.stock_minimo})
                              </option>
                            ))}
                          </select>
                        </div>

                        <div className="w-32">
                          <input
                            type="number"
                            min="1"
                            step="1"
                            placeholder="Cantidad"
                            value={fila.cantidad}
                            onChange={(e) => cambiarFila(index, 'cantidad', e.target.value)}
                            required
                            className="w-full bg-white border border-slate-200 rounded-md px-2.5 py-1.5 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                          />
                        </div>

                        <div>
                          <button
                            type="button"
                            onClick={() => quitarFila(index)}
                            disabled={filasItems.length <= 1}
                            className="text-slate-400 hover:text-rose-600 p-1 disabled:opacity-30"
                            title="Quitar línea"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setModalNuevoAbierto(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={guardandoPedido}
                  className="px-5 py-2 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg shadow-sm transition-all disabled:opacity-50"
                >
                  {guardandoPedido ? 'Guardando...' : 'Confirmar pedido'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal Recibir Pedido */}
      {modalRecibirAbierto && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-xl border border-slate-200 w-full max-w-md overflow-hidden animate-fadeIn">
            <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
              <div className="flex items-center gap-2">
                <Check className="w-5 h-5 text-emerald-600" />
                <h3 className="font-bold text-slate-900 text-base">
                  Recibir Pedido #{pedidoParaRecibir?.id}
                </h3>
              </div>
              <button
                onClick={() => setModalRecibirAbierto(false)}
                className="text-slate-400 hover:text-slate-600 rounded-lg p-1"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleConfirmarRecibir} className="p-6 space-y-4">
              {errorRecibir && (
                <div className="bg-rose-50 border border-rose-200 rounded-lg p-3 text-xs text-rose-800 flex items-start gap-2">
                  <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                  <span>{errorRecibir}</span>
                </div>
              )}

              <p className="text-xs text-slate-600">
                Al confirmar la recepción, las cantidades pedidas se sumarán automáticamente al inventario de la sucursal de destino.
              </p>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Fecha de Entrega Real <span className="text-rose-500">*</span>
                </label>
                <input
                  type="date"
                  max={hoyLocalString()}
                  value={fechaEntregaReal}
                  onChange={(e) => setFechaEntregaReal(e.target.value)}
                  required
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setModalRecibirAbierto(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={guardandoRecibir}
                  className="px-5 py-2 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg shadow-sm transition-all disabled:opacity-50"
                >
                  {guardandoRecibir ? 'Procesando...' : 'Confirmar recepción'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
