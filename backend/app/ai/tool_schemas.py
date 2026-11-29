from google.genai import types

TOOL_DECLARATIONS: list[types.FunctionDeclaration] = [
    types.FunctionDeclaration(
        name="consultar_stock",
        description="Consulta el stock actual por sucursal y/o producto (solo lectura).",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "sucursal_id": types.Schema(type=types.Type.INTEGER, description="ID de sucursal opcional"),
                "producto_id": types.Schema(type=types.Type.INTEGER, description="ID de producto opcional"),
            },
        ),
    ),
    types.FunctionDeclaration(
        name="productos_bajo_minimo",
        description="Lista productos activos cuyo stock actual es menor al stock mínimo, incluyendo la brecha.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "sucursal_id": types.Schema(type=types.Type.INTEGER, description="ID de sucursal opcional"),
            },
        ),
    ),
    types.FunctionDeclaration(
        name="productos_agotados",
        description="Lista pares producto-sucursal activos con cantidad igual a 0.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "sucursal_id": types.Schema(type=types.Type.INTEGER, description="ID de sucursal opcional"),
            },
        ),
    ),
    types.FunctionDeclaration(
        name="productos_baja_rotacion",
        description="Lista productos activos con ventas menores al umbral de baja rotación en los últimos N días.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "dias": types.Schema(type=types.Type.INTEGER, description="Número de días (por defecto 30)"),
            },
        ),
    ),
    types.FunctionDeclaration(
        name="ventas_por_producto",
        description="Lista los productos más vendidos (completadas) en un rango de fechas YYYY-MM-DD.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "desde": types.Schema(type=types.Type.STRING, description="Fecha inicio YYYY-MM-DD"),
                "hasta": types.Schema(type=types.Type.STRING, description="Fecha fin YYYY-MM-DD"),
                "sucursal_id": types.Schema(type=types.Type.INTEGER, description="ID de sucursal opcional"),
                "limite": types.Schema(type=types.Type.INTEGER, description="Máximo de productos (por defecto 10)"),
            },
        ),
    ),
    types.FunctionDeclaration(
        name="ventas_por_sucursal",
        description="Resume las ventas completadas por sucursal en un rango de fechas YYYY-MM-DD.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "desde": types.Schema(type=types.Type.STRING, description="Fecha inicio YYYY-MM-DD"),
                "hasta": types.Schema(type=types.Type.STRING, description="Fecha fin YYYY-MM-DD"),
            },
        ),
    ),
    types.FunctionDeclaration(
        name="tendencia_ventas",
        description="Calcula la variación porcentual de ventas de un producto entre las dos mitades de un periodo definido por desde y hasta (YYYY-MM-DD).",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "producto_id": types.Schema(type=types.Type.INTEGER, description="ID del producto"),
                "desde": types.Schema(type=types.Type.STRING, description="Fecha inicio YYYY-MM-DD"),
                "hasta": types.Schema(type=types.Type.STRING, description="Fecha fin YYYY-MM-DD"),
            },
            required=["producto_id"],
        ),
    ),
    types.FunctionDeclaration(
        name="pedidos_pendientes",
        description="Lista pedidos a proveedores en estado pendiente con indicador de si están vencidos.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "proveedor_id": types.Schema(type=types.Type.INTEGER, description="ID de proveedor opcional"),
            },
        ),
    ),
    types.FunctionDeclaration(
        name="kpi_resumen",
        description="Obtiene el resumen completo de los 7 KPIs del negocio en un rango de fechas.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "desde": types.Schema(type=types.Type.STRING, description="Fecha inicio YYYY-MM-DD"),
                "hasta": types.Schema(type=types.Type.STRING, description="Fecha fin YYYY-MM-DD"),
                "sucursal_id": types.Schema(type=types.Type.INTEGER, description="ID de sucursal opcional"),
            },
        ),
    ),
]
