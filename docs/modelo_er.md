# Modelo Entidad-Relación - SuperMercado Nova ERP

Este documento presenta el diagrama entidad-relación de la base de datos relacional de **SuperMercado Nova**, implementada con **SQLAlchemy 2.0** y **MySQL 8.0** (`InnoDB`, juego de caracteres `utf8mb4`).

---

## 1. Diagrama Entidad-Relación (Mermaid)

```mermaid
erDiagram
    SUCURSAL ||--o{ INVENTARIO : "alberga"
    SUCURSAL ||--o{ VENTA : "registra"
    SUCURSAL ||--o{ PEDIDO_PROVEEDOR : "recibe"

    CATEGORIA ||--o{ PRODUCTO : "clasifica"

    PROVEEDOR ||--o{ PRODUCTO : "suministra"
    PROVEEDOR ||--o{ PEDIDO_PROVEEDOR : "atiende"

    PRODUCTO ||--o{ INVENTARIO : "mantiene_stock"
    PRODUCTO ||--o{ DETALLE_VENTA : "se_vende_en"
    PRODUCTO ||--o{ DETALLE_PEDIDO : "se_solicita_en"

    INVENTARIO ||--o{ MOVIMIENTO_INVENTARIO : "genera"

    CLIENTE ||--o{ VENTA : "realiza"

    VENTA ||--o{ DETALLE_VENTA : "contiene"

    PEDIDO_PROVEEDOR ||--o{ DETALLE_PEDIDO : "contiene"

    SUCURSAL {
        int id PK
        string nombre
        string direccion
        string ciudad
        string telefono
        boolean activa
    }

    CATEGORIA {
        int id PK
        string nombre
        string descripcion
    }

    PROVEEDOR {
        int id PK
        string nombre
        string contacto
        string telefono
        string email
        boolean activo
    }

    PRODUCTO {
        int id PK
        string sku UK
        string nombre
        int categoria_id FK
        int proveedor_id FK
        decimal precio_venta
        decimal costo_unitario
        int stock_minimo
        boolean activo
    }

    INVENTARIO {
        int id PK
        int sucursal_id FK
        int producto_id FK
        int cantidad
    }

    MOVIMIENTO_INVENTARIO {
        int id PK
        int inventario_id FK
        string tipo
        int cantidad
        datetime fecha
        string referencia
    }

    CLIENTE {
        int id PK
        string nombre
        string email UK
        string telefono
        string direccion
        string ciudad
        datetime fecha_registro
    }

    VENTA {
        int id PK
        int sucursal_id FK
        int cliente_id FK
        datetime fecha
        decimal total
        string estado
    }

    DETALLE_VENTA {
        int id PK
        int venta_id FK
        int producto_id FK
        int cantidad
        decimal precio_unitario
        decimal costo_unitario
    }

    PEDIDO_PROVEEDOR {
        int id PK
        int proveedor_id FK
        int sucursal_id FK
        datetime fecha_pedido
        datetime fecha_esperada
        datetime fecha_entrega_real
        string estado
    }

    DETALLE_PEDIDO {
        int id PK
        int pedido_id FK
        int producto_id FK
        int cantidad
    }

    AGENTE_LOG {
        int id PK
        string agente
        string consulta
        text resumen_respuesta
        datetime fecha
    }
```

---

## 2. Decisiones de Diseño de la Base de Datos

1. **Snapshot de Costo y Precio en `DetalleVenta`:**
   - La tabla `detalle_venta` almacena de forma inmutable `precio_unitario` y `costo_unitario` en el instante exacto de la venta.
   - Esto previene inconsistencias históricas en los cálculos de ingresos y en el KPI de **Margen Bruto** cuando los precios del catálogo maestro en `producto` se actualizan con el tiempo.

2. **Trazabilidad Completa con `MovimientoInventario`:**
   - Cada variación física del stock en la tabla `inventario` (sea por venta completada, anulación de venta, recepción de pedido o ajuste manual por auditoría) genera una fila en `movimiento_inventario` con su tipo (`venta`, `reposicion`, `ajuste`), cantidad (positiva o negativa), fecha y referencia descriptiva.

3. **Auditoría e Inmutabilidad en `AgenteLog`:**
   - Cada consulta procesada por los agentes autónomos de Inteligencia Artificial (Inventario y Comercial) se registra en `agente_log` con sus parámetros de consulta, el diagnóstico emitido y la marca temporal UTC. Esto permite trazabilidad operativa y auditoría de decisiones sugeridas por el LLM.

4. **Restricción de Unicidad en Inventario:**
   - La tabla `inventario` aplica una restricción única compuesta `UNIQUE (sucursal_id, producto_id)` con índice, garantizando que no existan registros duplicados para un mismo par producto-sucursal en la cadena.

5. **Precisión Financiera con `Numeric(10, 2)`:**
   - Todos los importes monetarios (`total`, `precio_venta`, `costo_unitario`, `precio_unitario`) emplean tipos decimales exactos en base de datos (`Numeric(10, 2)` de SQLAlchemy / `DECIMAL(10, 2)` en MySQL), evitando errores de redondeo de punto flotante en la facturación y los reportes financieros.

6. **Manejo Homogéneo de Fechas en UTC:**
   - Las fechas de transacciones y auditoría se almacenan en UTC naive/aware en base de datos, convirtiéndose a la zona horaria del negocio (`America/Bogota`) en la capa de servicios y en la presentación al usuario final.
