// Cliente HTTP para consultar la API del ERP SuperMercado Nova
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

/**
 * Función base para realizar peticiones e interpretar respuestas y errores del backend.
 * Si la respuesta no es OK, extrae el mensaje de error del backend en formato:
 * {"error": {"codigo", "mensaje", "detalle"}}.
 */
async function request(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  };

  try {
    const response = await fetch(url, { ...options, headers });
    if (!response.ok) {
      let mensajeError = `Error HTTP ${response.status}: ${response.statusText}`;
      try {
        const errorData = await response.json();
        if (errorData && errorData.error && errorData.error.mensaje) {
          mensajeError = errorData.error.mensaje;
        } else if (errorData && errorData.detail) {
          mensajeError = typeof errorData.detail === 'string'
            ? errorData.detail
            : JSON.stringify(errorData.detail);
        }
      } catch {
        // Fallback si la respuesta no es JSON
      }
      throw new Error(mensajeError);
    }
    // Si la respuesta es 204 No Content, no intentar parsear JSON
    if (response.status === 204) {
      return null;
    }
    return await response.json();
  } catch (err) {
    throw err;
  }
}

// ==========================================
// SUCURSALES Y CATEGORÍAS
// ==========================================
export async function getSucursales({ skip = 0, limit = 100 } = {}) {
  return request(`/sucursales?skip=${skip}&limit=${limit}`);
}

export async function listarCategorias({ skip = 0, limit = 100 } = {}) {
  return request(`/categorias?skip=${skip}&limit=${limit}`);
}

// ==========================================
// KPIS Y REPORTES
// ==========================================
export async function getKpiResumen({ desde, hasta, sucursalId } = {}) {
  const params = new URLSearchParams();
  if (desde) params.append('desde', desde);
  if (hasta) params.append('hasta', hasta);
  if (sucursalId) params.append('sucursal_id', sucursalId);

  const query = params.toString();
  return request(`/kpi/resumen${query ? `?${query}` : ''}`);
}

// ==========================================
// CHATBOT Y AGENTES
// ==========================================
export async function enviarPregunta(pregunta) {
  return request('/chat', {
    method: 'POST',
    body: JSON.stringify({ pregunta }),
  });
}

// Compatibilidad previa
export async function postChat(mensaje) {
  return enviarPregunta(mensaje);
}

export async function ejecutarAgenteInventario(sucursal_id = null) {
  return request('/agentes/inventario', {
    method: 'POST',
    body: JSON.stringify({ sucursal_id: sucursal_id || null }),
  });
}

// Compatibilidad previa
export async function postAgenteInventario({ sucursalId } = {}) {
  return ejecutarAgenteInventario(sucursalId);
}

export async function ejecutarAgenteComercial({ desde, hasta, sucursal_id = null, sucursalId = null } = {}) {
  return request('/agentes/comercial', {
    method: 'POST',
    body: JSON.stringify({
      desde,
      hasta,
      sucursal_id: sucursal_id || sucursalId || null,
    }),
  });
}

// Compatibilidad previa
export async function postAgenteComercial({ desde, hasta, sucursalId } = {}) {
  return ejecutarAgenteComercial({ desde, hasta, sucursal_id: sucursalId });
}

export async function listarLogsAgentes(limite = 20) {
  return request(`/agentes/logs?limite=${limite}`);
}

// Compatibilidad previa
export async function getAgentesLogs({ limite = 20 } = {}) {
  return listarLogsAgentes(limite);
}

// ==========================================
// VENTAS
// ==========================================
export async function listarVentas({ skip = 0, limit = 100 } = {}) {
  return request(`/ventas?skip=${skip}&limit=${limit}`);
}

export async function registrarVenta(datos) {
  return request('/ventas', {
    method: 'POST',
    body: JSON.stringify(datos),
  });
}

export async function anularVenta(id) {
  return request(`/ventas/${id}/anular`, {
    method: 'POST',
  });
}

// ==========================================
// INVENTARIO
// ==========================================
export async function listarInventario({ sucursal_id, bajo_minimo } = {}) {
  const params = new URLSearchParams();
  if (sucursal_id) params.append('sucursal_id', sucursal_id);
  if (bajo_minimo !== undefined && bajo_minimo !== null && bajo_minimo !== '') {
    params.append('bajo_minimo', bajo_minimo);
  }
  const query = params.toString();
  return request(`/inventario${query ? `?${query}` : ''}`);
}

export async function ajustarInventario(id, datos) {
  return request(`/inventario/${id}/ajuste`, {
    method: 'PATCH',
    body: JSON.stringify(datos),
  });
}

// ==========================================
// PRODUCTOS
// ==========================================
export async function listarProductos({ skip = 0, limit = 500 } = {}) {
  return request(`/productos?skip=${skip}&limit=${limit}`);
}

export async function obtenerProducto(id) {
  return request(`/productos/${id}`);
}

export async function crearProducto(datos) {
  return request('/productos', {
    method: 'POST',
    body: JSON.stringify(datos),
  });
}

export async function actualizarProducto(id, datos) {
  return request(`/productos/${id}`, {
    method: 'PUT',
    body: JSON.stringify(datos),
  });
}

export async function eliminarProducto(id) {
  return request(`/productos/${id}`, {
    method: 'DELETE',
  });
}

// ==========================================
// CLIENTES
// ==========================================
export async function listarClientes({ skip = 0, limit = 500 } = {}) {
  return request(`/clientes?skip=${skip}&limit=${limit}`);
}

export async function obtenerCliente(id) {
  return request(`/clientes/${id}`);
}

export async function crearCliente(datos) {
  return request('/clientes', {
    method: 'POST',
    body: JSON.stringify(datos),
  });
}

export async function actualizarCliente(id, datos) {
  return request(`/clientes/${id}`, {
    method: 'PUT',
    body: JSON.stringify(datos),
  });
}

export async function eliminarCliente(id) {
  return request(`/clientes/${id}`, {
    method: 'DELETE',
  });
}

// ==========================================
// PROVEEDORES
// ==========================================
export async function listarProveedores({ skip = 0, limit = 500 } = {}) {
  return request(`/proveedores?skip=${skip}&limit=${limit}`);
}

export async function obtenerProveedor(id) {
  return request(`/proveedores/${id}`);
}

export async function crearProveedor(datos) {
  return request('/proveedores', {
    method: 'POST',
    body: JSON.stringify(datos),
  });
}

export async function actualizarProveedor(id, datos) {
  return request(`/proveedores/${id}`, {
    method: 'PUT',
    body: JSON.stringify(datos),
  });
}

export async function eliminarProveedor(id) {
  return request(`/proveedores/${id}`, {
    method: 'DELETE',
  });
}

// ==========================================
// PEDIDOS A PROVEEDOR
// ==========================================
export async function listarPedidos({ skip = 0, limit = 500 } = {}) {
  return request(`/pedidos?skip=${skip}&limit=${limit}`);
}

export async function obtenerPedido(id) {
  return request(`/pedidos/${id}`);
}

export async function crearPedido(datos) {
  return request('/pedidos', {
    method: 'POST',
    body: JSON.stringify(datos),
  });
}

export async function recibirPedido(id, datos = {}) {
  return request(`/pedidos/${id}/recibir`, {
    method: 'POST',
    body: JSON.stringify(datos),
  });
}

export async function cancelarPedido(id) {
  return request(`/pedidos/${id}/cancelar`, {
    method: 'POST',
  });
}
