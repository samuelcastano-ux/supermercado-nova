# Documentación de Indicadores Clave de Rendimiento (KPIs)

Este documento detalla la definición, fórmula matemática/lógica, periodo de análisis y fuentes de datos de los 7 KPIs del sistema **SuperMercado Nova ERP**, implementados en `backend/app/services/kpi_service.py`.

---

## 1. Ventas Totales

- **Definición:** Suma del importe monetario total de todas las ventas con estado completada realizadas durante el periodo de análisis consultado (para toda la cadena o para una sucursal específica).
- **Fórmula:**
  $$\text{Ventas Totales} = \sum \text{venta.total} \quad \text{donde } \text{venta.estado} = \text{'completada'} \land \text{venta.fecha} \in [\text{dt\_desde}, \text{dt\_hasta}]$$
- **Periodo de análisis:** Configurable por el usuario mediante los parámetros `desde` y `hasta`. Por defecto toma los últimos 30 días (`fecha_hasta - 29 días` a `fecha_hasta`).
- **Fuente de datos:** Tabla `venta`.
- **Unidad:** Moneda (Pesos Colombianos - COP).

---

## 2. Ticket Promedio

- **Definición:** Valor promedio facturado por cada transacción de venta completada dentro del periodo analizado.
- **Fórmula:**
  $$\text{Ticket Promedio} = \frac{\text{Ventas Totales}}{\text{Cantidad de Ventas Completadas}}$$
  *(Si la cantidad de ventas es 0, el valor resultante es \$0.00).*
- **Periodo de análisis:** Mismo periodo seleccionado para las ventas (`desde` a `hasta`).
- **Fuente de datos:** Tabla `venta`.
- **Unidad:** Moneda (Pesos Colombianos - COP).

---

## 3. Nivel de Agotamiento

- **Definición:** Fotografía en tiempo real (instantánea actual, independiente del rango de fechas) que mide el porcentaje de desabastecimiento. Evalúa la cantidad de elementos con stock agotado (`inventario.cantidad = 0`).
  - **Vista global (sin filtro de sucursal):** pares producto-sucursal activos con cantidad 0, entre el total de pares activos (productos activos × sucursales activas), por 100.
  - **Vista por sucursal (con sucursal_id):** productos activos con cantidad 0 en esa sucursal, entre total de productos activos, por 100.
- **Fórmula:**
  - **Vista global (sin filtro de sucursal):**
    $$\text{Nivel de Agotamiento (\%)} = \frac{\text{Pares (producto activo, sucursal activa) con cantidad } = 0}{\text{Total de productos activos} \times \text{Total de sucursales activas}} \times 100$$
  - **Vista por sucursal (con sucursal_id):**
    $$\text{Nivel de Agotamiento (\%)} = \frac{\text{Productos activos con stock } = 0 \text{ en la sucursal}}{\text{Total de productos activos}} \times 100$$
- **Periodo de análisis:** Foto actual (tiempo real al momento de la consulta).
- **Fuente de datos:** Tablas `inventario`, `producto` y `sucursal`.
- **Unidad:** Porcentaje (`%`).

---

## 4. Productos de Baja Rotación

- **Definición:** Cantidad de productos activos del catálogo cuya suma acumulada de unidades vendidas en los **últimos 30 días** sea estrictamente menor al umbral de rotación definido en el sistema (`UMBRAL_BAJA_ROTACION = 10` unidades).
- **Regla de negocio:**
  - El cálculo parte de todos los productos donde `producto.activo = True`.
  - Se realiza un `LEFT JOIN` a los detalles de venta completadas en los últimos 30 días (`Venta.fecha >= hoy - 29 días` en hora local `America/Bogota` convertida a UTC).
  - Se suman las unidades vendidas por producto mediante `COALESCE(SUM(detalle_venta.cantidad), 0)`.
  - Se contabilizan aquellos productos cuya suma sea estrictamente menor a 10 unidades vendidas (incluyendo productos con 0 ventas).
- **Fórmula:**
  $$\text{Productos de Baja Rotación} = \text{COUNT}(p) \quad \text{donde } p.\text{activo} = \text{True} \land \sum_{30\text{d}} \text{unidades vendidas}(p) < 10$$
- **Periodo de análisis:** Ventana fija de los últimos 30 días respecto a la fecha actual del sistema.
- **Fuente de datos:** Tablas `producto`, `detalle_venta` y `venta`.
- **Unidad:** Cantidad entera de productos.

---

## 5. Margen Bruto

- **Definición:** Porcentaje de rentabilidad bruta obtenido a partir de la diferencia entre los ingresos netos facturados por productos y el costo de adquisición de las mercancías vendidas en el periodo consultado.
- **Fórmula:**
  $$\text{Margen Bruto (\%)} = \frac{\text{Ingresos de Detalles} - \text{Costos de Detalles}}{\text{Ingresos de Detalles}} \times 100$$
  donde:
  $$\text{Ingresos de Detalles} = \sum (\text{detalle\_venta.precio\_unitario} \times \text{detalle\_venta.cantidad})$$
  $$\text{Costos de Detalles} = \sum (\text{detalle\_venta.costo\_unitario} \times \text{detalle\_venta.cantidad})$$
- **Periodo de análisis:** Configurable por el usuario (`desde` a `hasta`).
- **Fuente de datos:** Tablas `detalle_venta` y `venta`.
- **Unidad:** Porcentaje (`%`).

---

## 6. Cumplimiento de Pedidos a Proveedor

- **Definición:** Porcentaje de pedidos de reabastecimiento que tenían fecha esperada vencida o cumplida (`fecha_esperada <= hoy`) y que fueron efectivamente entregados a tiempo (`estado = 'entregado'` y `fecha_entrega_real <= fecha_esperada`).
- **Fórmula:**
  $$\text{Cumplimiento (\%)} = \frac{\text{Pedidos entregados a tiempo con fecha esperada } \le \text{hoy}}{\text{Total de pedidos con fecha esperada } \le \text{hoy}} \times 100$$
  *(Si no existen pedidos vencidos o con fecha esperada cumplida, se asigna 100.00% por defecto).*
- **Periodo de análisis:** Histórico acumulado con `fecha_esperada <= hoy`.
- **Fuente de datos:** Tabla `pedido_proveedor`.
- **Unidad:** Porcentaje (`%`).

---

## 7. Clientes Recurrentes

- **Definición:** Cantidad de clientes registrados individuales que realizaron más de una compra completada dentro del periodo de análisis consultado.
- **Fórmula:**
  $$\text{Clientes Recurrentes} = \text{COUNT}(c) \quad \text{donde } c \in \text{venta.cliente\_id} \land \text{COUNT}(\text{venta.id}) > 1$$
  *(Excluye ventas registradas sin cliente identificado / consumidor final).*
- **Periodo de análisis:** Configurable por el usuario (`desde` a `hasta`).
- **Fuente de datos:** Tablas `venta` y `cliente`.
- **Unidad:** Cantidad entera de clientes.
