# Documentación de Indicadores Clave de Rendimiento (KPIs)

Este documento detalla la definición, fórmula, periodo de análisis y fuentes de datos de los 7 KPIs del sistema **SuperMercado Nova ERP**, implementados en `backend/app/services/kpi_service.py`.

---

## 1. Ventas Totales

- **Definición:** Suma del importe monetario total de todas las ventas con estado `completada` realizadas durante el periodo consultado (para toda la cadena o para una sucursal específica).
- **Fórmula:**

  ```text
  Ventas Totales = suma de venta.total
  donde venta.estado = 'completada'
  y venta.fecha está dentro de [desde, hasta]
  ```

- **Periodo de análisis:** Configurable mediante los parámetros `desde` y `hasta`. Por defecto toma los últimos 30 días (desde `hasta` - 29 días hasta `hasta`).
- **Fuente de datos:** Tabla `venta`.
- **Unidad:** Moneda (pesos colombianos, COP).

---

## 2. Ticket Promedio

- **Definición:** Valor promedio facturado por cada transacción de venta completada dentro del periodo analizado.
- **Fórmula:**

  ```text
  Ticket Promedio = Ventas Totales / Cantidad de ventas completadas
  ```

  Si la cantidad de ventas es 0, el valor resultante es 0.
- **Periodo de análisis:** El mismo periodo de las ventas (`desde` a `hasta`).
- **Fuente de datos:** Tabla `venta`.
- **Unidad:** Moneda (COP).

---

## 3. Nivel de Agotamiento

- **Definición:** Fotografía del estado actual del inventario, independiente del rango de fechas. Mide el porcentaje de pares agotados, es decir, con `inventario.cantidad = 0`.
  - **Vista global (sin filtro de sucursal):** pares producto-sucursal activos con cantidad 0, entre el total de pares activos (productos activos por sucursales activas).
  - **Vista por sucursal (con `sucursal_id`):** productos activos con cantidad 0 en esa sucursal, entre el total de productos activos.
- **Fórmula, vista global:**

  ```text
  Nivel de Agotamiento (%) = pares activos con cantidad = 0
                             / (productos activos x sucursales activas) x 100
  ```

- **Fórmula, vista por sucursal:**

  ```text
  Nivel de Agotamiento (%) = productos activos con cantidad = 0 en la sucursal
                             / total de productos activos x 100
  ```

- **Periodo de análisis:** Foto actual, al momento de la consulta.
- **Fuente de datos:** Tablas `inventario`, `producto` y `sucursal`.
- **Unidad:** Porcentaje (%).

---

## 4. Productos de Baja Rotación

- **Definición:** Cantidad de productos activos cuyas unidades vendidas en los últimos 30 días son estrictamente menores que el umbral de rotación (`UMBRAL_BAJA_ROTACION = 10`).
- **Regla de negocio:**
  - El cálculo parte de todos los productos con `producto.activo = True`.
  - Se hace un `LEFT JOIN` con las ventas completadas de los últimos 30 días. La fecha se calcula en hora local (`America/Bogota`) y se convierte a UTC para comparar.
  - Se suman las unidades por producto con `COALESCE(SUM(detalle_venta.cantidad), 0)`.
  - Se cuentan los productos con suma menor a 10, incluidos los que tienen 0 ventas.
- **Fórmula:**

  ```text
  Productos de Baja Rotación = cantidad de productos p
  donde p.activo = verdadero
  y las unidades vendidas de p en los últimos 30 días < 10
  ```

- **Periodo de análisis:** Ventana fija de los últimos 30 días, respecto a la fecha actual del sistema.
- **Fuente de datos:** Tablas `producto`, `detalle_venta` y `venta`.
- **Unidad:** Cantidad de productos.

---

## 5. Margen Bruto

- **Definición:** Porcentaje de rentabilidad bruta entre los ingresos de los productos vendidos y su costo de adquisición, en el periodo consultado.
- **Fórmula:**

  ```text
  Margen Bruto (%) = (Ingresos - Costos) / Ingresos x 100

  donde:
  Ingresos = suma de (precio_unitario x cantidad) en detalle_venta
  Costos   = suma de (costo_unitario x cantidad) en detalle_venta
  ```

- **Periodo de análisis:** Configurable (`desde` a `hasta`).
- **Fuente de datos:** Tablas `detalle_venta` y `venta`.
- **Unidad:** Porcentaje (%).

---

## 6. Cumplimiento de Pedidos a Proveedor

- **Definición:** Porcentaje de pedidos con fecha esperada vencida o cumplida (`fecha_esperada <= hoy`) que fueron entregados a tiempo (`estado = 'entregado'` y `fecha_entrega_real <= fecha_esperada`).
- **Fórmula:**

  ```text
  Cumplimiento (%) = pedidos entregados a tiempo con fecha esperada <= hoy
                     / total de pedidos con fecha esperada <= hoy x 100
  ```

  Si no hay pedidos vencidos, el valor se asigna en 100,00% por defecto.
- **Periodo de análisis:** Histórico acumulado con `fecha_esperada <= hoy`.
- **Fuente de datos:** Tabla `pedido_proveedor`.
- **Unidad:** Porcentaje (%).

---

## 7. Clientes Recurrentes

- **Definición:** Cantidad de clientes que realizaron más de una compra completada dentro del periodo consultado.
- **Fórmula:**

  ```text
  Clientes Recurrentes = cantidad de clientes c
  donde el número de ventas completadas de c > 1
  ```

  Las ventas sin cliente identificado (consumidor final) no se cuentan.
- **Periodo de análisis:** Configurable (`desde` a `hasta`).
- **Fuente de datos:** Tablas `venta` y `cliente`.
- **Unidad:** Cantidad de clientes.