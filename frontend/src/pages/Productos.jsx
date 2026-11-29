import React, { useEffect, useState } from 'react';
import {
  Package,
  Plus,
  Edit2,
  Trash2,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  X,
} from 'lucide-react';
import {
  listarProductos,
  crearProducto,
  actualizarProducto,
  eliminarProducto,
  listarCategorias,
  listarProveedores,
} from '../api/cliente';

const formatearMoneda = (val) =>
  new Intl.NumberFormat('es-CO', {
    style: 'currency',
    currency: 'COP',
    maximumFractionDigits: 0,
  }).format(Number(val) || 0);

export default function Productos() {
  const [productos, setProductos] = useState([]);
  const [categorias, setCategorias] = useState([]);
  const [proveedores, setProveedores] = useState([]);

  const [cargando, setCargando] = useState(true);
  const [errorGlobal, setErrorGlobal] = useState(null);
  const [mensajeExito, setMensajeExito] = useState(null);

  // Modal Crear / Editar
  const [modalAbierto, setModalAbierto] = useState(false);
  const [productoEditando, setProductoEditando] = useState(null);
  const [guardando, setGuardando] = useState(false);
  const [errorForm, setErrorForm] = useState(null);

  // Campos del formulario
  const [sku, setSku] = useState('');
  const [nombre, setNombre] = useState('');
  const [categoriaId, setCategoriaId] = useState('');
  const [proveedorId, setProveedorId] = useState('');
  const [precioVenta, setPrecioVenta] = useState('');
  const [costoUnitario, setCostoUnitario] = useState('');
  const [stockMinimo, setStockMinimo] = useState('10');
  const [activo, setActivo] = useState(true);

  const cargarDatos = async () => {
    setCargando(true);
    setErrorGlobal(null);
    try {
      const [prods, cats, provs] = await Promise.all([
        listarProductos({ skip: 0, limit: 500 }),
        listarCategorias({ skip: 0, limit: 100 }),
        listarProveedores({ skip: 0, limit: 500 }),
      ]);
      setProductos(prods || []);
      setCategorias(cats || []);
      setProveedores(provs || []);
    } catch (err) {
      setErrorGlobal(err.message || 'Error al cargar productos');
    } finally {
      setCargando(false);
    }
  };

  useEffect(() => {
    cargarDatos();
  }, []);

  const categoriasMap = Object.fromEntries(categorias.map((c) => [c.id, c.nombre]));
  const proveedoresMap = Object.fromEntries(proveedores.map((p) => [p.id, p.nombre]));

  const abrirModalCrear = () => {
    setProductoEditando(null);
    setSku('');
    setNombre('');
    setCategoriaId(categorias[0]?.id ? String(categorias[0].id) : '');
    setProveedorId(proveedores[0]?.id ? String(proveedores[0].id) : '');
    setPrecioVenta('');
    setCostoUnitario('');
    setStockMinimo('10');
    setActivo(true);
    setErrorForm(null);
    setModalAbierto(true);
  };

  const abrirModalEditar = (prod) => {
    setProductoEditando(prod);
    setSku(prod.sku);
    setNombre(prod.nombre);
    setCategoriaId(String(prod.categoria_id));
    setProveedorId(String(prod.proveedor_id));
    setPrecioVenta(String(prod.precio_venta));
    setCostoUnitario(String(prod.costo_unitario));
    setStockMinimo(String(prod.stock_minimo));
    setActivo(prod.activo);
    setErrorForm(null);
    setModalAbierto(true);
  };

  const handleGuardar = async (e) => {
    e.preventDefault();
    setErrorForm(null);

    // Validaciones
    if (!nombre.trim()) {
      setErrorForm('El nombre del producto es obligatorio.');
      return;
    }

    if (!sku.trim()) {
      setErrorForm('El código SKU es obligatorio.');
      return;
    }

    const pVenta = Number(precioVenta);
    const pCosto = Number(costoUnitario);
    const sMin = Number(stockMinimo);

    if (isNaN(pVenta) || pVenta <= 0) {
      setErrorForm('El precio de venta debe ser un número mayor a 0.');
      return;
    }

    if (isNaN(pCosto) || pCosto <= 0) {
      setErrorForm('El costo unitario debe ser un número mayor a 0.');
      return;
    }

    if (pVenta <= pCosto) {
      setErrorForm('El precio de venta debe ser estrictamente mayor que el costo unitario.');
      return;
    }

    if (!Number.isInteger(sMin) || sMin < 0) {
      setErrorForm('El stock mínimo debe ser un número entero mayor o igual a 0.');
      return;
    }

    setGuardando(true);
    try {
      const payload = {
        sku: sku.trim(),
        nombre: nombre.trim(),
        categoria_id: Number(categoriaId),
        proveedor_id: Number(proveedorId),
        precio_venta: pVenta.toFixed(2),
        costo_unitario: pCosto.toFixed(2),
        stock_minimo: sMin,
        activo: Boolean(activo),
      };

      if (productoEditando) {
        await actualizarProducto(productoEditando.id, payload);
        setMensajeExito(`Producto "${payload.nombre}" actualizado correctamente.`);
      } else {
        await crearProducto(payload);
        setMensajeExito(`Producto "${payload.nombre}" creado exitosamente.`);
      }

      setModalAbierto(false);
      await cargarDatos();
    } catch (err) {
      setErrorForm(err.message || 'Error al guardar el producto');
    } finally {
      setGuardando(false);
    }
  };

  const handleEliminar = async (prod) => {
    const confirmar = window.confirm(
      `¿Está seguro de eliminar o desactivar el producto "${prod.nombre}"?`
    );
    if (!confirmar) return;

    setErrorGlobal(null);
    setMensajeExito(null);
    try {
      await eliminarProducto(prod.id);
      setMensajeExito(`Producto "${prod.nombre}" procesado correctamente.`);
      await cargarDatos();
    } catch (err) {
      setErrorGlobal(err.message || `Error al procesar el producto #${prod.id}`);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Encabezado */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Catálogo de Productos</h1>
          <p className="text-sm text-slate-500">Gestión de referencias, precios, márgenes y stocks mínimos</p>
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
            onClick={abrirModalCrear}
            className="flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 rounded-lg text-xs font-semibold shadow-sm transition-all"
          >
            <Plus className="w-4 h-4" />
            <span>Nuevo producto</span>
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

      {/* Tabla de Productos */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200/80 overflow-hidden">
        <div className="p-4 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-sm font-bold text-slate-800">Listado General de Productos</h2>
          <span className="text-xs text-slate-400">Total: {productos.length}</span>
        </div>

        {cargando && productos.length === 0 ? (
          <div className="p-12 text-center text-slate-500">
            <RefreshCw className="w-8 h-8 mx-auto animate-spin text-emerald-600 mb-3" />
            <p className="text-sm font-medium">Cargando catálogo...</p>
          </div>
        ) : productos.length === 0 ? (
          <div className="p-12 text-center text-slate-500">
            <Package className="w-8 h-8 mx-auto text-slate-300 mb-2" />
            <p className="text-sm">No hay productos registrados.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-600">
              <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider text-[10px] border-b border-slate-200">
                <tr>
                  <th className="py-3 px-4 font-semibold">SKU</th>
                  <th className="py-3 px-4 font-semibold">Nombre</th>
                  <th className="py-3 px-4 font-semibold">Categoría</th>
                  <th className="py-3 px-4 font-semibold">Proveedor</th>
                  <th className="py-3 px-4 font-semibold text-right">Precio Venta</th>
                  <th className="py-3 px-4 font-semibold text-right">Costo</th>
                  <th className="py-3 px-4 font-semibold text-right">Stock Mínimo</th>
                  <th className="py-3 px-4 font-semibold text-center">Estado</th>
                  <th className="py-3 px-4 font-semibold text-center">Acciones</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {productos.map((p) => {
                  const nombreCat = categoriasMap[p.categoria_id] || `#${p.categoria_id}`;
                  const nombreProv = proveedoresMap[p.proveedor_id] || `#${p.proveedor_id}`;

                  return (
                    <tr key={p.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-3 px-4 font-mono font-medium text-slate-900">{p.sku}</td>
                      <td className="py-3 px-4 font-medium text-slate-800">{p.nombre}</td>
                      <td className="py-3 px-4 text-slate-600">{nombreCat}</td>
                      <td className="py-3 px-4 text-slate-600">{nombreProv}</td>
                      <td className="py-3 px-4 text-right font-bold text-slate-900">
                        {formatearMoneda(p.precio_venta)}
                      </td>
                      <td className="py-3 px-4 text-right text-slate-500">
                        {formatearMoneda(p.costo_unitario)}
                      </td>
                      <td className="py-3 px-4 text-right font-semibold text-slate-700">{p.stock_minimo}</td>
                      <td className="py-3 px-4 text-center">
                        <span
                          className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold ${
                            p.activo
                              ? 'bg-emerald-100 text-emerald-800'
                              : 'bg-slate-100 text-slate-600'
                          }`}
                        >
                          {p.activo ? 'Activo' : 'Inactivo'}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-center">
                        <div className="inline-flex items-center gap-1.5">
                          <button
                            onClick={() => abrirModalEditar(p)}
                            className="p-1 text-slate-600 hover:text-emerald-700 rounded transition-colors"
                            title="Editar producto"
                          >
                            <Edit2 className="w-3.5 h-3.5" />
                          </button>
                          <button
                            onClick={() => handleEliminar(p)}
                            className="p-1 text-slate-400 hover:text-rose-600 rounded transition-colors"
                            title="Eliminar o desactivar"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Modal Crear / Editar Producto */}
      {modalAbierto && (
        <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-xl border border-slate-200 w-full max-w-lg overflow-hidden animate-fadeIn">
            <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
              <div className="flex items-center gap-2">
                <Package className="w-5 h-5 text-emerald-600" />
                <h3 className="font-bold text-slate-900 text-base">
                  {productoEditando ? 'Editar Producto' : 'Nuevo Producto'}
                </h3>
              </div>
              <button
                onClick={() => setModalAbierto(false)}
                className="text-slate-400 hover:text-slate-600 rounded-lg p-1"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleGuardar} className="p-6 space-y-4">
              {errorForm && (
                <div className="bg-rose-50 border border-rose-200 rounded-lg p-3 text-xs text-rose-800 flex items-start gap-2">
                  <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                  <span>{errorForm}</span>
                </div>
              )}

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    SKU <span className="text-rose-500">*</span>
                  </label>
                  <input
                    type="text"
                    value={sku}
                    onChange={(e) => setSku(e.target.value)}
                    required
                    placeholder="Ej. LAC-001"
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500 font-mono"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Estado
                  </label>
                  <select
                    value={activo ? 'true' : 'false'}
                    onChange={(e) => setActivo(e.target.value === 'true')}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  >
                    <option value="true">Activo</option>
                    <option value="false">Inactivo</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Nombre del Producto <span className="text-rose-500">*</span>
                </label>
                <input
                  type="text"
                  value={nombre}
                  onChange={(e) => setNombre(e.target.value)}
                  required
                  placeholder="Ej. Leche Entera 1L"
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Categoría <span className="text-rose-500">*</span>
                  </label>
                  <select
                    value={categoriaId}
                    onChange={(e) => setCategoriaId(e.target.value)}
                    required
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  >
                    {categorias.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.nombre}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Proveedor <span className="text-rose-500">*</span>
                  </label>
                  <select
                    value={proveedorId}
                    onChange={(e) => setProveedorId(e.target.value)}
                    required
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  >
                    {proveedores.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.nombre}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Precio Venta <span className="text-rose-500">*</span>
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    value={precioVenta}
                    onChange={(e) => setPrecioVenta(e.target.value)}
                    required
                    placeholder="5000"
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Costo Unit. <span className="text-rose-500">*</span>
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    value={costoUnitario}
                    onChange={(e) => setCostoUnitario(e.target.value)}
                    required
                    placeholder="3500"
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Stock Mín. <span className="text-rose-500">*</span>
                  </label>
                  <input
                    type="number"
                    step="1"
                    min="0"
                    value={stockMinimo}
                    onChange={(e) => setStockMinimo(e.target.value)}
                    required
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>
              </div>

              <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setModalAbierto(false)}
                  className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={guardando}
                  className="px-5 py-2 text-xs font-semibold text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg shadow-sm transition-all disabled:opacity-50"
                >
                  {guardando ? 'Guardando...' : 'Guardar producto'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
