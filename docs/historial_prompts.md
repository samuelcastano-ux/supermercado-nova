# Historial de prompts
# 1. Prompt
# ROL
Eres un desarrollador senior de Python y FastAPI. Vas a crear desde cero la base
de un sistema ERP llamado "SuperMercado Nova" para un trabajo universitario.
Todos los datos son ficticios.

# OBJETIVO DE ESTA FASE
Crear el esqueleto del proyecto, el modelo de base de datos con SQLAlchemy y un
script de carga de datos de prueba (seed) reproducible.
NO implementes endpoints, frontend, IA ni dashboard todavía.

# ESTRUCTURA A CREAR
Crea exactamente esta estructura dentro de la carpeta raíz `supermercado-nova/`:

backend/
  app/
    __init__.py
    main.py              (solo una app FastAPI vacía con GET /health que devuelve {"status": "ok"})
    config.py            (pydantic-settings; lee DATABASE_URL y UMBRAL_BAJA_ROTACION desde .env)
    database.py          (engine, SessionLocal, Base declarativa)
    models/
      __init__.py
      sucursal.py
      categoria.py
      proveedor.py
      producto.py
      inventario.py
      cliente.py
      venta.py           (incluye DetalleVenta)
      pedido.py          (PedidoProveedor y DetallePedido)
      movimiento.py      (MovimientoInventario)
      agente_log.py
  seed.py
  requirements.txt
  .env.example
docs/
  historial_prompts.md   (vacío por ahora, con el título "# Historial de prompts")
.gitignore                (ignora .env, __pycache__, *.db, node_modules, venv)
README.md                 (solo título y una frase; se completará en la Fase 5)

# REQUISITOS DE MODELOS
- SQLAlchemy 2.0 con Mapped[] y mapped_column().
- Claves foráneas e índices según el modelo ER de abajo.
- Restricción única (sucursal_id, producto_id) en inventario.
- Restricción única en producto.sku.
- Montos con Numeric(10, 2), nunca float.
- Usar `DateTime` con valor por defecto en UTC para fechas de venta y movimientos.
- Cada modelo con __repr__ corto.

# MODELO (resumen)
sucursal(id, nombre, ciudad, activa)
categoria(id, nombre)
proveedor(id, nombre, email, activo)
producto(id, sku UNIQUE, nombre, categoria_id FK, proveedor_id FK,
         precio_venta, costo_unitario, stock_minimo, activo)
inventario(id, sucursal_id FK, producto_id FK, cantidad, UNIQUE(sucursal_id, producto_id))
cliente(id, nombre, email, ciudad, fecha_registro)
venta(id, sucursal_id FK, cliente_id FK NULLABLE, fecha, total, estado)
detalle_venta(id, venta_id FK, producto_id FK, cantidad, precio_unitario, costo_unitario)
pedido_proveedor(id, proveedor_id FK, sucursal_id FK, fecha_pedido, fecha_esperada,
                 fecha_entrega_real NULLABLE, estado)
detalle_pedido(id, pedido_id FK, producto_id FK, cantidad)
movimiento_inventario(id, inventario_id FK, tipo, cantidad, fecha, referencia)
agente_log(id, agente, consulta, resumen_respuesta, fecha)

Valores válidos (validar a nivel de aplicación, no con ENUM de BD):
- venta.estado: "completada", "anulada"
- pedido_proveedor.estado: "pendiente", "entregado", "cancelado"
- movimiento_inventario.tipo: "venta", "reposicion", "ajuste"

# SEED (seed.py)
Debe poblar la base con datos ficticios COHERENTES:
- 3 sucursales (por ejemplo: "Nova Centro", "Nova Norte", "Nova Sur"), todas en Medellín
  o ciudades ficticias.
- 6 categorías (Lácteos, Panadería, Bebidas, Aseo, Abarrotes, Frutas y verduras).
- 5 proveedores ficticios con correos de dominio .example.com.
- 40 productos con SKU, precio de venta mayor que costo (margen entre 20% y 45%),
  stock_minimo entre 5 y 20.
- Inventario para cada producto en cada sucursal, con cantidades realistas, y algunos
  productos deliberadamente bajo el mínimo y algunos agotados (para probar agentes luego).
- 150 clientes ficticios.
- Ventas de los últimos 90 días (unas 3.000 en total) con detalles coherentes. Cada
  detalle usa el costo_unitario actual del producto como snapshot.
- Algunos pedidos a proveedores, con fechas esperadas y reales, algunos a tiempo y
  otros con retraso.
- Movimientos de inventario que correspondan a las ventas y reposiciones.

Reglas del seed:
- Debe ser idempotente: si ya hay datos, pregunta antes de borrar, o usa un flag --reset.
- Usa random con semilla fija (random.seed(42)) para que los datos sean reproducibles.
- Imprime un resumen al final: cuántas filas se insertaron por tabla.

# CONFIGURACIÓN
.env.example debe contener SOLO valores de ejemplo, sin claves reales:
DATABASE_URL=sqlite:///./supermercado_nova.db
UMBRAL_BAJA_ROTACION=10
OPENAI_API_KEY=tu_clave_aqui
LLM_PROVIDER=openai

requirements.txt: fastapi, uvicorn, sqlalchemy>=2.0, pydantic-settings, python-dotenv,
pytest, httpx. Sin librerías adicionales.

# CRITERIOS DE ACEPTACIÓN (verifícalos antes de terminar)
1. `pip install -r requirements.txt` termina sin errores.
2. `python seed.py` crea el archivo .db y muestra el resumen de filas.
3. `uvicorn app.main:app --reload` (desde backend/) arranca y GET /health responde {"status":"ok"}.
4. Ninguna cadena sensible está escrita en el código; todo se lee de .env.
5. No hay código de endpoints CRUD, ni de IA, ni de frontend.

# ENTREGA
Al terminar, muéstrame:
- El árbol de archivos creado.
- Los comandos exactos para ejecutar el proyecto.
- El resumen que imprimió seed.py.

# 2. Prompt con correcciones
# ROL
Eres un desarrollador senior de Python y FastAPI. Vas a crear desde cero la base
de un sistema ERP llamado "SuperMercado Nova" para un trabajo universitario.
Todos los datos son ficticios. La base de datos es MySQL 8.0.

# OBJETIVO DE ESTA FASE
Crear el esqueleto del proyecto, el modelo de base de datos con SQLAlchemy y un
script de carga de datos de prueba (seed) reproducible.
NO implementes endpoints CRUD, frontend, IA ni dashboard todavía.

# ESTRUCTURA A CREAR
Crea exactamente esta estructura dentro de la carpeta raíz `supermercado-nova/`:

backend/
  app/
    __init__.py
    main.py              (app FastAPI vacía con GET /health que devuelve {"status": "ok"})
    config.py            (pydantic-settings; lee DATABASE_URL, UMBRAL_BAJA_ROTACION desde .env)
    database.py          (engine, SessionLocal, Base declarativa)
    models/
      __init__.py
      sucursal.py
      categoria.py
      proveedor.py
      producto.py
      inventario.py
      cliente.py
      venta.py           (incluye DetalleVenta)
      pedido.py          (PedidoProveedor y DetallePedido)
      movimiento.py      (MovimientoInventario)
      agente_log.py
  seed.py
  requirements.txt
  .env.example
docs/
  historial_prompts.md   (con el título "# Historial de prompts")
.gitignore               (ignora .env, __pycache__, venv, *.db)
README.md                (solo título y una frase; se completa en la Fase 5)

# CONEXIÓN A MYSQL
- DATABASE_URL tiene el formato: mysql+pymysql://usuario:clave@host:puerto/base
- Usar el driver pymysql. Agregarlo a requirements.txt.
- En database.py, crear el engine con pool_pre_ping=True.
- Las tablas se crean con Base.metadata.create_all(engine) dentro de seed.py.
- Todas las tablas usan charset utf8mb4 y motor InnoDB (para claves foráneas y transacciones).
  Si SQLAlchemy no lo aplica por defecto, configúralo con __table_args__.

# REQUISITOS DE MODELOS
- SQLAlchemy 2.0 con Mapped[] y mapped_column().
- Claves foráneas e índices según el modelo ER de abajo.
- Restricción única (sucursal_id, producto_id) en inventario.
- Restricción única en producto.sku.
- Montos con Numeric(10, 2), nunca float.
- Fechas de venta y movimientos con DateTime y valor por defecto en UTC.
- Cada modelo con __repr__ corto.

# MODELO
sucursal(id, nombre, ciudad, activa)
categoria(id, nombre)
proveedor(id, nombre, email, activo)
producto(id, sku UNIQUE, nombre, categoria_id FK, proveedor_id FK,
         precio_venta, costo_unitario, stock_minimo, activo)
inventario(id, sucursal_id FK, producto_id FK, cantidad, UNIQUE(sucursal_id, producto_id))
cliente(id, nombre, email, ciudad, fecha_registro)
venta(id, sucursal_id FK, cliente_id FK NULLABLE, fecha, total, estado)
detalle_venta(id, venta_id FK, producto_id FK, cantidad, precio_unitario, costo_unitario)
pedido_proveedor(id, proveedor_id FK, sucursal_id FK, fecha_pedido, fecha_esperada,
                 fecha_entrega_real NULLABLE, estado)
detalle_pedido(id, pedido_id FK, producto_id FK, cantidad)
movimiento_inventario(id, inventario_id FK, tipo, cantidad, fecha, referencia)
agente_log(id, agente, consulta, resumen_respuesta, fecha)

Valores válidos (validar en la aplicación, no con ENUM de MySQL):
- venta.estado: "completada", "anulada"
- pedido_proveedor.estado: "pendiente", "entregado", "cancelado"
- movimiento_inventario.tipo: "venta", "reposicion", "ajuste"

# SEED (seed.py)
- 3 sucursales ficticias.
- 6 categorías (Lácteos, Panadería, Bebidas, Aseo, Abarrotes, Frutas y verduras).
- 5 proveedores con correos de dominio .example.com.
- 40 productos con SKU, precio_venta mayor que costo_unitario (margen entre 20% y 45%),
  stock_minimo entre 5 y 20.
- Inventario para cada producto en cada sucursal, con algunos productos bajo el mínimo
  y algunos agotados.
- 150 clientes ficticios.
- Ventas de los últimos 90 días (unas 3.000) con detalles coherentes. Cada detalle usa
  el costo_unitario actual del producto como snapshot.
- Algunos pedidos a proveedores, a tiempo y con retraso.
- Movimientos de inventario que correspondan a ventas y reposiciones.

Reglas del seed:
- Idempotente: si ya hay datos, no los duplica. Si se pasa el flag --reset, borra y recrea.
- random.seed(42) para que los datos sean reproducibles.
- Al final imprime un resumen con el número de filas insertadas por tabla.

# CONFIGURACIÓN
.env.example debe contener SOLO valores de ejemplo, sin claves reales:
DATABASE_URL=mysql+pymysql://nova_app:CAMBIA_ESTA_CLAVE@127.0.0.1:3306/supermercado_nova
UMBRAL_BAJA_ROTACION=10
OPENAI_API_KEY=tu_clave_aqui
LLM_PROVIDER=openai

requirements.txt: fastapi, uvicorn, sqlalchemy>=2.0, pymysql, pydantic-settings,
python-dotenv, pytest, httpx. Sin librerías adicionales.

# CRITERIOS DE ACEPTACIÓN
1. `pip install -r requirements.txt` termina sin errores.
2. `python seed.py` conecta a MySQL, crea las tablas y muestra el resumen de filas.
3. `uvicorn app.main:app --reload` (desde backend/) arranca y GET /health responde {"status":"ok"}.
4. Ninguna contraseña ni clave está escrita en el código; todo se lee de .env.
5. No hay endpoints CRUD, IA ni frontend.

# ENTREGA
Al terminar, muéstrame:
- El árbol de archivos creado.
- Los comandos exactos para ejecutar el proyecto.
- El resumen que imprimió seed.py.
- Cualquier desviación respecto a lo pedido, explicada.

# 3. Prompt
# ROL
Eres un desarrollador senior de Python y FastAPI. Continúas el proyecto
"SuperMercado Nova" (ERP para una cadena de supermercados ficticia). La base de
datos es MySQL 8.0 con SQLAlchemy 2.0. Todos los datos son ficticios.

# CONTEXTO ACTUAL (ya existe, NO lo rehagas)
- Modelos SQLAlchemy en backend/app/models/ (sucursal, categoria, proveedor,
  producto, inventario, cliente, venta, detalle_venta, pedido_proveedor,
  detalle_pedido, movimiento_inventario, agente_log).
- backend/seed.py funciona y carga datos coherentes.
- backend/app/config.py lee .env con ruta absoluta. Campos: DATABASE_URL,
  TEST_DATABASE_URL, UMBRAL_BAJA_ROTACION (default 10), OPENAI_API_KEY, LLM_PROVIDER.
- GET /health ya funciona.

# OBJETIVO DE ESTA FASE
Implementar la capa de negocio y la API REST: CRUD, flujo de venta atómico,
pedidos a proveedores, cálculo de 6 KPI (+1 adicional), exportación CSV,
manejo de errores y pruebas con pytest. NO implementes chatbot, agentes,
ni frontend.

# ESTRUCTURA NUEVA A CREAR
backend/app/
  routers/
    sucursales.py
    categorias.py
    proveedores.py
    productos.py
    clientes.py
    inventario.py       (consulta y ajuste manual de stock)
    ventas.py           (registrar y anular ventas)
    pedidos.py          (crear, consultar y recibir pedidos a proveedor)
    kpi.py
    reportes.py
  schemas/              (un archivo por módulo, con Pydantic v2)
  services/
    venta_service.py
    pedido_service.py
    kpi_service.py
  errors.py             (excepciones de negocio y manejadores globales)
backend/tests/
  conftest.py
  test_ventas.py
  test_pedidos.py
  test_kpi.py
  test_reportes.py
backend/app/main.py     (registrar routers y manejadores de error)
backend/.env.example    (agregar TEST_DATABASE_URL con valor de ejemplo)

# REGLAS DE NEGOCIO (cúmplelas exactamente)

## Ventas (services/venta_service.py)
- Entrada: sucursal_id, cliente_id (opcional), items: lista de
  {producto_id, cantidad}. Mínimo un item. Cantidad entera > 0.
- Si el mismo producto aparece dos veces, sumar las cantidades antes de validar.
- Validar: sucursal activa, cada producto activo, cliente existente si se envía.
- Dentro de UNA transacción:
  1. Bloquear las filas de inventario de esa sucursal con SELECT ... FOR UPDATE
     (evita ventas simultáneas que dejen stock negativo).
  2. Si algún producto no tiene stock suficiente, lanzar error de negocio
     StockInsuficienteError con el detalle de los productos afectados. NO se
     crea ninguna fila.
  3. Crear venta (estado "completada", total = suma de subtotales).
  4. Crear detalle_venta con precio_unitario = producto.precio_venta y
     costo_unitario = producto.costo_unitario (snapshot histórico).
  5. Descontar inventario.cantidad.
  6. Crear movimiento_inventario tipo "venta", referencia "VENTA-{id}".
- Responde 201 con la venta completa y sus detalles.

## Anulación de venta
- POST /ventas/{id}/anular. Solo si estado = "completada". Si ya está anulada,
  responde 409.
- Restaura el stock de cada detalle y registra movimiento tipo "ajuste",
  referencia "ANULACION-{id}". Cambia estado a "anulada". Todo en una transacción.

## Pedidos a proveedor (services/pedido_service.py)
- Crear: proveedor activo, sucursal activa, items con producto que pertenezca
  a ese proveedor. estado = "pendiente". fecha_pedido = hoy. fecha_esperada
  obligatoria y >= fecha_pedido.
- Recibir: POST /pedidos/{id}/recibir. Solo si estado = "pendiente", si no 409.
  En una transacción: estado = "entregado", fecha_entrega_real = hoy (o la que
  envíe el cliente, sin ser futura), suma cada cantidad al inventario de la
  sucursal (crea la fila de inventario si no existe) y registra movimiento
  tipo "reposicion", referencia "PEDIDO-{id}".
- Cancelar: POST /pedidos/{id}/cancelar. Solo si estado = "pendiente". No toca
  inventario.

## Inventario
- GET /inventario?sucursal_id=&bajo_minimo=true|false
  Devuelve producto, sucursal, cantidad, stock_minimo, y bandera bajo_minimo.
- PATCH /inventario/{id}/ajuste con {cantidad_nueva, motivo}. Registra
  movimiento tipo "ajuste" con la diferencia. cantidad_nueva >= 0.

## CRUD
- Sucursales, categorías, proveedores, productos, clientes: GET lista (con
  paginación skip/limit), GET por id, POST, PUT, DELETE.
- DELETE es lógico: marca activo=false (sucursal, proveedor, producto).
  Las categorías y clientes sí se borran físicamente solo si no tienen
  referencias; si las tienen, responde 409.
- Productos: no se puede borrar un producto con ventas o pedidos; responde 409
  y sugiere desactivarlo.
- Códigos HTTP: 201 al crear, 200 al consultar o actualizar, 204 al borrar,
  404 si no existe, 409 si viola una regla de negocio, 422 si la entrada es inválida.
- SKU único: si ya existe, responde 409.

## KPI (services/kpi_service.py)
Endpoint: GET /kpi/resumen?desde=YYYY-MM-DD&hasta=YYYY-MM-DD&sucursal_id=(opcional)
Por defecto: últimos 30 días. Usa solo ventas con estado "completada" salvo que
se indique lo contrario. Cada KPI debe devolverse con: nombre, definicion,
formula, periodo (desde y hasta), fuente (tablas usadas), valor y unidad.

Los KPI obligatorios:
1. Ventas totales. Suma de venta.total de ventas completadas en el periodo.
   Unidad: moneda.
2. Ticket promedio. Ventas totales / número de ventas completadas. Si no hay
   ventas, valor = 0 (no dividir entre cero).
3. Nivel de agotamiento. Productos activos con inventario.cantidad = 0 en la
   sucursal (o todas) / productos activos × 100. Es una foto actual, no del periodo;
   indícalo en la definición.
4. Productos de baja rotación. Número de productos activos cuyas unidades
   vendidas en los últimos 30 días son menores que UMBRAL_BAJA_ROTACION. Usa
   siempre los últimos 30 días, sin importar el periodo consultado; indícalo.
5. Margen bruto. (SUM(precio_unitario × cantidad) − SUM(costo_unitario × cantidad))
   / SUM(precio_unitario × cantidad) × 100. Usa detalle_venta de ventas completadas.
6. Cumplimiento de pedidos. Pedidos entregados con fecha_entrega_real <= fecha_esperada
   / pedidos cuya fecha_esperada <= hoy × 100. Si no hay pedidos vencidos, valor = 100 y lo indicas.

KPI adicional:
7. Clientes recurrentes. Clientes con más de una venta completada en el periodo.

Dashboard: el endpoint debe devolver también ventas por sucursal y ventas por
día (para gráficos en la Fase 4), además de los 7 KPI.

## Reportes
- GET /reportes/ventas.csv?desde=&hasta=&sucursal_id=
  Devuelve CSV (text/csv) con encabezado: venta_id, fecha, sucursal, cliente,
  producto, cantidad, precio_unitario, subtotal, estado.
  Usa el encoding utf-8 con BOM para que Excel muestre bien las tildes.

# VALIDACIONES Y ERRORES
- Pydantic v2 para todas las entradas. Montos Decimal, nunca float.
- Manejador global de errores: formato único de respuesta
  {"error": {"codigo": "...", "mensaje": "...", "detalle": ...}}
- Ningún error debe mostrar trazas ni la cadena de conexión.
- Logging básico de cada venta y pedido con su id (sin datos personales).

# PRUEBAS (pytest)
- conftest.py usa TEST_DATABASE_URL. Crea las tablas al inicio de la sesión y
  las elimina al final. Antes de cada test, vacía las tablas.
- test_ventas.py:
  * Venta exitosa descuenta stock y crea movimientos.
  * Stock insuficiente responde 409 y NO cambia inventario ni crea venta.
  * Producto inactivo responde 409.
  * Anulación restaura stock; anular dos veces responde 409.
  * Dos items del mismo producto se suman antes de validar.
- test_pedidos.py:
  * Recibir pedido aumenta inventario y registra reposición.
  * Recibir dos veces responde 409.
  * Pedido con producto de otro proveedor responde 409.
- test_kpi.py:
  * Ventas totales y ticket promedio coinciden con un cálculo manual sobre datos
    de prueba pequeños creados en el test.
  * Ticket promedio sin ventas devuelve 0, sin error.
- test_reportes.py:
  * El CSV tiene el encabezado correcto y el número de filas esperado.
- Cada test es independiente y no depende del orden.
- Comando: `pytest -v` desde backend/ debe pasar todos los tests.

# CRITERIOS DE ACEPTACIÓN
1. `pytest -v` pasa todos los tests.
2. `uvicorn app.main:app --reload` arranca sin errores.
3. GET /docs muestra todos los endpoints con su esquema.
4. Una venta real vía POST /ventas descuenta stock en la base de datos
   supermercado_nova (no en la de pruebas).
5. Ningún secreto está escrito en el código.
6. Todo el código y los mensajes de error están en español.

# ENTREGA
Al terminar, muéstrame:
- El árbol de archivos nuevos y modificados.
- El resultado de `pytest -v` con el conteo de tests.
- Un ejemplo de request y response para POST /ventas, POST /pedidos/{id}/recibir
  y GET /kpi/resumen.
- Cualquier desviación respecto a lo pedido, explicada.

# 4. Prompt
Corrige los tests que fallan con NameError. En tests/test_kpi.py y
tests/test_reportes.py, la función recibe el parámetro `db_session`, pero el
código usa `db.add_all(...)`. Reemplaza `db.` por `db_session.` en todas las
llamadas (add_all, add, commit, flush, query, etc.) de esos dos archivos.

Después:
1. Revisa que no quede ninguna referencia a `db` que no esté definida.
2. Ejecuta `python -m pytest -v` desde backend/.
3. Si algún test de KPI o reportes falla por una diferencia real en el cálculo,
   no cambies el test para que pase: explícame cuál es el valor esperado, cuál
   es el valor obtenido y qué parte de la fórmula de kpi_service.py lo causa.

# 5. Prompt
Corrige dos puntos en el proyecto, sin tocar nada más.

1. Zona horaria: crea en app/config.py una constante TIMEZONE = "America/Bogota"
   (usa zoneinfo.ZoneInfo). Las fechas se siguen guardando en UTC en la base de
   datos. Pero "hoy" en kpi_service.py y pedido_service.py debe calcularse con
   datetime.now(ZoneInfo(TIMEZONE)).date(). En ventas_por_dia, convierte cada
   fecha a la zona local antes de agrupar por día.

2. Nivel de agotamiento: cámbialo a esta regla.
   - Si se envía sucursal_id: productos activos con inventario.cantidad = 0 en esa
     sucursal / productos activos × 100.
   - Si no se envía sucursal_id: pares (producto activo, sucursal activa) con
     cantidad = 0 / total de pares producto-sucursal activos × 100.
   Actualiza la definición y la fórmula en el JSON para que describan exactamente
   esta regla. Añade un test que compruebe ambos casos con datos pequeños.

Después ejecuta python -m pytest -v y dime el resumen. No cambies otros KPI.

# 6. Prompt
En `backend/app/services/kpi_service.py`, revisa el filtro de fechas sobre `Venta.fecha`.
Como `Venta.fecha` se guarda en UTC en MySQL (naive UTC) y `desde` / `hasta` representan fechas calendario en `America/Bogota`:
- `inicio_utc` debe ser `datetime.combine(desde, time.min, tzinfo=tz_local).astimezone(timezone.utc).replace(tzinfo=None)`
- `fin_utc` debe ser `datetime.combine(hasta, time.max, tzinfo=tz_local).astimezone(timezone.utc).replace(tzinfo=None)`

Aplica ese mismo criterio de conversión local -> UTC para el rango de 30 días de "Productos de baja rotación" y verifica que `test_kpi_ventas_totales_y_ticket_promedio_manual` pase. Ejecuta `python -m pytest -v` y muéstrame el resultado.

# 7. Prompt
Modifica `backend/seed.py` para que existan productos de venta lenta, sin cambiar
nada más del script.

1. Elige 6 productos fijos de la lista (por ejemplo, los 6 últimos por id) y márcalos
   como de venta lenta en una constante SLOW_SELLER_IDS al inicio del archivo.
2. Al generar las ventas, incluye esos productos en menos del 2% de los detalles, de
   forma que cada uno acumule menos de 10 unidades vendidas en los últimos 30 días.
   Mantén random.seed(42).
3. Mantén su inventario normal: deben tener stock para que sigan apareciendo en
   inventario y en el dashboard.
4. Ejecuta `python seed.py --reset` y muestra el resumen de filas.
5. Después, consulta GET /kpi/resumen y dime el valor de "Productos de baja rotación"
   y la lista de ids de los productos marcados.

No cambies otros KPI ni modelos.

# 8. Prompt
Corrige el bucle infinito en `backend/seed.py` al generar detalles de venta:
- Verifica que `SLOW_SELLER_IDS` sea un `set[int]` con los IDs enteros de los 6 últimos productos creados (`{p.id for p in productos[-6:]}`).
- No uses bucles `while` para filtrar productos. Separa previamente dos listas en memoria: `productos_normales = [p for p in productos if p.id not in SLOW_SELLER_IDS]` y `productos_lentos = [p for p in productos if p.id in SLOW_SELLER_IDS]`.
- Para cada ítem de venta, elige con probabilidad del 98.5% desde `productos_normales` y 1.5% desde `productos_lentos` usando `random.choice`, garantizando que el script termine en menos de 5 segundos.

# 9.Prompt
En `backend/seed.py`, dentro de `seed_database`, cierra el bloque `with SessionLocal() as session:` donde se consulta `existing_sucursales` ANTES de llamar a `Base.metadata.drop_all(bind=engine)` y `Base.metadata.create_all(bind=engine)` (para evitar un auto-deadlock de metadatos en MySQL entre `session` y `engine`), y abre un nuevo `with SessionLocal() as session:` debajo para insertar los datos. Ejecuta `python seed.py --reset` y muéstrame el resumen.

# 10.Prompt
Corrige el KPI "Productos de baja rotación" y ajusta los datos de venta lenta en `backend/`:

1. En `backend/app/services/kpi_service.py`, revisa y corrige el cálculo de `Productos de baja rotación`:
   - Parte de `Producto` (solo `Producto.activo.is_(True)`) con `outerjoin` (`LEFT JOIN`) a `DetalleVenta` y `Venta` (poniendo las condiciones `Venta.estado == "completada"` y `Venta.fecha >= limite_30d_utc` dentro de la cláusula `ON` del `outerjoin` para no perder los productos con 0 ventas).
   - Calcula `func.coalesce(func.sum(DetalleVenta.cantidad), 0)` agrupando por `Producto.id` (NUNCA `COUNT` de filas).
   - Cuenta los productos cuya suma de unidades sea estrictamente menor que `UMBRAL_BAJA_ROTACION` (`10`).
   - Imprime o muéstrame el SQL compilado final que se ejecuta.

2. Añade en `backend/tests/test_kpi.py` un test unitario/integración que cree 3 productos activos con 9, 10 y 0 unidades vendidas en los últimos 30 días (más un producto inactivo con 0 unidades para validar que no se cuente) y verifique que el KPI "Productos de baja rotación" devuelve exactamente `2` (el de 9 y el de 0).

3. En `backend/seed.py`, ajusta la generación de ventas para `SLOW_SELLER_IDS` (`{p.id for p in productos[-6:]}`) de modo que la suma de cantidades (`SUM(cantidad)`) de cada uno de los 6 productos en los últimos 30 días quede estrictamente entre `1` y `8` unidades (`< 10`), manteniendo `random.seed(42)` y sin alterar el resto del catálogo ni las ventas normales (por ejemplo, bajando la probabilidad de `productos_lentos` de `0.015` a `0.004` con `qty = 1`).

4. Ejecuta `python -m pytest -v` y muéstrame el resultado completo de la suite y el SQL final de `kpi_service.py`.

# 11.Prompt
# CAMBIO DE PROVEEDOR: USAR GOOGLE GEMINI
Esta sección reemplaza cualquier mención anterior a OpenAI.

1. SDK: usa el paquete google-genai (agrégalo a requirements.txt). No uses
   google-generativeai, que está obsoleto.

2. Configuración en backend/app/config.py:
   - LLM_PROVIDER: str = "gemini"
   - GEMINI_API_KEY: str = ""
   - GEMINI_MODEL: str = "gemini-3.5-flash-lite"
   - Elimina OPENAI_API_KEY de config.py.

3. backend/.env.example debe contener solo:
   LLM_PROVIDER=gemini
   GEMINI_API_KEY=tu_clave_aqui
   GEMINI_MODEL=gemini-3.5-flash-lite

4. llm_client.py implementa solo Gemini.
   - Si GEMINI_API_KEY está vacía, lanza un error de servicio no disponible.
   - Usa function calling de Gemini: declara cada tool con types.FunctionDeclaration
     y types.Tool. Lee las llamadas de la respuesta y devuelve los resultados con
     types.Part.from_function_response.
   - Si la API responde con error de cuota (429), devuelve HTTP 503 con código
     "cuota_ia_agotada" y el mensaje "Se alcanzó el límite gratuito de la API.
     Intenta de nuevo más tarde."

5. Seguridad: nunca imprimas la clave, ni en logs, ni en mensajes de error, ni en
   las respuestas HTTP.

6. Pruebas: ninguna prueba llama a la API real. Mantén el cliente falso de la
   Fase 3 y verifica que sin GEMINI_API_KEY responde 503 con
   "servicio_ia_no_disponible".

7. Cuota: el plan gratuito tiene límites por minuto y por día. Respeta el máximo de
   5 llamadas por pregunta del chatbot y una sola llamada principal por ejecución
   de agente, más sus tool calls.

# 12.Prompt
# CONTEXTO
Continúas el proyecto "SuperMercado Nova" (ERP con FastAPI y MySQL). El cliente
de Gemini ya existe en backend/app/services/llm_client.py con sus tests en
tests/test_llm_client.py, y pasan. NO lo muevas ni lo reescribas. Solo impórtalo.
Las pruebas actuales pasan (16). La carpeta app/ai/ NO existe todavía.

# OBJETIVO DE ESTA PARTE (3A)
Crear las herramientas de consulta, el chatbot con tool calling y el endpoint
POST /chat. NO crees agentes todavía.

# ARCHIVOS A CREAR
- backend/app/ai/__init__.py
- backend/app/ai/tools.py
- backend/app/ai/tool_schemas.py
- backend/app/ai/chatbot.py
- backend/app/routers/chat.py
- backend/tests/test_tools.py
- backend/tests/test_chat.py

En backend/app/main.py, registra el router con app.include_router(chat.router).

# TOOLS (app/ai/tools.py): SOLO LECTURA
Cada tool consulta MySQL con SQLAlchemy y devuelve un diccionario serializable.
Si no hay datos: lista vacía y "sin_datos": true. Nunca inventa valores.
Máximo 50 filas por respuesta. Ninguna tool modifica la base de datos.

1. consultar_stock(sucursal_id?, producto_id?)
2. productos_bajo_minimo(sucursal_id?): cantidad < stock_minimo, con la brecha.
3. productos_agotados(sucursal_id?): pares producto-sucursal con cantidad = 0.
4. productos_baja_rotacion(dias=30): misma regla que app/services/kpi_service.py.
5. ventas_por_producto(desde, hasta, sucursal_id?, limite=10): solo completadas.
6. ventas_por_sucursal(desde, hasta): solo completadas.
7. tendencia_ventas(producto_id, dias=60): variación en % entre las dos mitades
   del periodo. Si hay menos de 7 días con datos: "sin_datos_suficientes": true.
8. pedidos_pendientes(proveedor_id?): con indicador de vencido.
9. kpi_resumen(desde?, hasta?, sucursal_id?): llama a kpi_service, sin duplicar lógica.

Zona horaria: "hoy" y los periodos usan America/Bogota. Los datos están en UTC;
convierte antes de agrupar por día.

# CHATBOT (app/ai/chatbot.py)
- Recibe una pregunta en español y usa llm_client.py.
- Bucle de tool calling con máximo 5 llamadas por pregunta.
- Cada cifra de la respuesta debe venir de una tool. Si las tools devuelven
  "sin_datos" o lista vacía, la respuesta debe decirlo explícitamente.
- Devuelve la respuesta, las tools usadas y un resumen de sus resultados.
- Si el modelo da una cifra sin haber llamado una tool, reintenta una vez.
- Prompt de sistema: eres el asistente de SuperMercado Nova; respondes solo con
  datos de las herramientas; no tomas decisiones de compra; si la pregunta está
  fuera del negocio, lo dices.

# ENDPOINT (app/routers/chat.py)
POST /chat, body {"pregunta": str de 1 a 500 caracteres}.
- Sin GEMINI_API_KEY: 503 con código "servicio_ia_no_disponible".
- Cuota agotada: 503 con código "cuota_ia_agotada".
- Errores con el formato {"error": {"codigo", "mensaje", "detalle"}}.
  Nunca muestres la clave ni trazas.

# PRUEBAS (sin llamadas reales a la API)
- test_tools.py: un producto con 3 unidades y mínimo 10 aparece en
  productos_bajo_minimo con brecha 7. productos_baja_rotacion coincide con kpi_service.
- test_chat.py: sin clave responde 503. Con un cliente falso que llama a una tool,
  la respuesta incluye las tools usadas. Con un producto sin datos, dice que no hay datos.
- Usa TEST_DATABASE_URL. Cada test es independiente.

# ENTREGA
Responde con:
- Lista de archivos creados y modificados.
- Resultado de python -m pytest -v.
- Confirmación de que POST /chat aparece en /docs.
- Cualquier desviación, explicada.

# 13. Prompt
# CONTEXTO
Continúas el proyecto "SuperMercado Nova" (ERP con FastAPI y MySQL). Ya existen:
- Chatbot POST /chat funcionando (app/ai/chatbot.py) con tools en app/ai/tools.py.
- Cliente de Gemini en app/services/llm_client.py.
- Tabla agente_log en app/models/agente_log.py.

# IMPORTANTE: SOLO CREA Y MODIFICA ARCHIVOS
- NO ejecutes pytest, uvicorn, pip ni ningún otro comando.
- NO hagas llamadas reales al modelo de IA.
- El usuario ejecutará las pruebas manualmente. No intentes verificarlas tú.

# OBJETIVO
Crear dos agentes con responsabilidades distintas y sus endpoints.

# PRINCIPIO CLAVE
El CÓDIGO calcula el orden de prioridad, las cantidades de reposición, las tendencias
y los totales. El MODELO solo redacta la explicación a partir de esos resultados.
El modelo NUNCA decide el orden ni inventa cifras.

# ARCHIVOS A CREAR
- backend/app/ai/agents/__init__.py
- backend/app/ai/agents/base_agent.py
- backend/app/ai/agents/inventario_agent.py
- backend/app/ai/agents/comercial_agent.py
- backend/app/routers/agentes.py
- backend/tests/test_agentes.py

ARCHIVO A MODIFICAR:
- backend/app/main.py: agrega app.include_router(agentes.router), junto a chat.

# REINTENTOS ANTE SATURACIÓN (modificar llm_client.py)
- Si Gemini responde 503 UNAVAILABLE, reintenta hasta 2 veces con pausas de 3 y 6
  segundos. Si sigue fallando, responde HTTP 503 con código "servicio_ia_saturado"
  y mensaje "El servicio de IA está saturado. Intenta de nuevo en unos minutos."
- La pausa debe ser un parámetro inyectable con valor por defecto real. Los tests
  deben pasar valor 0 para no esperar.
- Aplica lo mismo al chatbot.

# AGENTE 1: ANALISTA DE INVENTARIO (inventario_agent.py)
Entrada: sucursal_id (opcional).
Código determinista:
1. Obtiene productos_agotados y productos_bajo_minimo para la sucursal indicada.
2. Calcula criticidad = (stock_minimo - cantidad) / stock_minimo por cada par.
3. Ordena: primero agotados (cantidad = 0), luego por criticidad descendente,
   y como desempate por nombre de producto ascendente.
4. Cantidad sugerida = max(0, stock_minimo * 2 - cantidad).
5. Arma hallazgos y recomendaciones con esos valores.
Modelo: recibe esos resultados y redacta un resumen en español y los criterios de
priorización en lenguaje claro.

# AGENTE 2: ANALISTA COMERCIAL (comercial_agent.py)
Entrada: desde, hasta (fechas), sucursal_id (opcional).
Código determinista:
1. Obtiene kpi_resumen del periodo. Ventas totales, ticket promedio y ventas por
   sucursal deben reportarse EXACTAMENTE como los devuelve kpi_resumen.
2. Obtiene ventas_por_producto (top 10). Para los 5 primeros, tendencia_ventas.
3. Obtiene productos_baja_rotacion. Para los 3 primeros, tendencia_ventas.
4. Arma hallazgos con esas cifras.
Modelo: redacta un resumen en español, identifica tendencias y propone acciones
comerciales (promoción, reubicación, revisión de precio, ajuste de compra), cada una
justificada con una cifra de los hallazgos.

# CONTRATO DE RESPUESTA (base_agent.py)
{
  "agente": "inventario" | "comercial",
  "resumen": str,
  "hallazgos": [str],
  "recomendaciones": [str],
  "tools_usadas": [str],
  "generado_por_ia": true,
  "aviso": "Generado por IA: requiere validación humana"
}
Si una tool devuelve "sin_datos": true, el hallazgo debe decir "No hay datos para ...".

# TRAZABILIDAD
- Cada ejecución crea una fila en agente_log: agente, consulta (la entrada en texto,
  sin datos personales), resumen_respuesta (primeros 500 caracteres del resumen) y fecha.
- Si la ejecución falla, no se guarda fila.

# ENDPOINTS (app/routers/agentes.py)
- POST /agentes/inventario  body: {"sucursal_id": int | null}
- POST /agentes/comercial   body: {"desde": "YYYY-MM-DD", "hasta": "YYYY-MM-DD",
                             "sucursal_id": int | null}
  Valida desde <= hasta y un rango máximo de 365 días. Si no se cumple, 422.
- GET /agentes/logs?limite=20  últimas ejecuciones, más recientes primero.
Errores con formato {"error": {"codigo", "mensaje", "detalle"}}. Nunca muestres la clave.

# PRUEBAS (solo escribirlas; NO ejecutarlas)
Escribe backend/tests/test_agentes.py usando el cliente falso de los tests existentes:
- El agente de inventario ordena agotados primero, luego por criticidad.
  Con tres productos (cantidad 0, 5 y 8, todos con mínimo 10), el orden es 0, 5, 8.
- Stock 3 con mínimo 10 da cantidad sugerida 17.
- Cada ejecución crea una fila en agente_log.
- POST /agentes/comercial con desde > hasta responde 422.
- Las ventas totales del agente coinciden con kpi_resumen.

# ENTREGA
Responde solo con:
- Lista de archivos creados y modificados.
- Nombre de cada endpoint nuevo y su función.
- Cualquier desviación respecto a lo pedido, explicada.
No pegues resultados de pruebas porque no las ejecutaste.

# 14. Prompt
En `backend/app/errors.py` (en `validation_error_handler`), usa `from fastapi.encoders import jsonable_encoder` para serializar `exc.errors()` (por ejemplo `jsonable_encoder(exc.errors())`) antes de pasarlo a `_error_response` / `JSONResponse`, evitando el error `TypeError: Object of type ValueError is not JSON serializable` cuando un `@model_validator` lanza un `ValueError`. Luego ejecuta `python -m pytest -v` y confirma que los 25 tests pasan.

# 15. Prompt
# AJUSTES DE CALIDAD A LOS AGENTES Y MANEJO DE ERRORES
# IMPORTANTE: SOLO MODIFICA ARCHIVOS. NO ejecutes pytest, uvicorn, pip ni comandos.
# NO hagas llamadas reales al modelo de IA.

## 1. Agente comercial (app/ai/agents/comercial_agent.py)
- El modelo solo puede afirmar cifras que estén en los hallazgos.
- Prohibido mencionar causas que no estén en los datos: caducidad, mermas,
  estancamiento, competencia, precios, temporadas o cualquier explicación externa.
- Si una tool devuelve "sin_datos_suficientes": true, el texto debe decir
  "No hay datos suficientes para medir tendencia (menos de 7 días con ventas)."
  sin interpretarlo como problema.
- Cada variación porcentual debe ir acompañada de las unidades vendidas en el
  primer periodo y en el segundo. Si el primer periodo tiene menos de 10 unidades,
  agrega "base pequeña, interpretar con cautela".
- Si tendencia_ventas (app/ai/tools.py) no devuelve esas unidades por periodo,
  agrégalas a su respuesta.

## 2. Recomendaciones comerciales (comercial_agent.py)
- La lista "recomendaciones" se genera por código, no por el modelo: una
  recomendación por cada producto con tendencia negativa, o sin datos suficientes,
  que aparezca en los hallazgos.
- Cada recomendación debe citar la cifra del producto que la justifica
  (variación o unidades).
- Elimina cualquier recomendación que use ventas_totales o ticket_promedio
  como justificación de un producto concreto.

## 3. Agente de inventario (app/ai/agents/inventario_agent.py)
- El campo "resumen" debe incluir todos los productos, o terminar con
  "y N productos más; ver la lista de hallazgos" si hay más de 15.
- No cambies el orden, las criticidades ni las cantidades sugeridas.

## 4. Manejo de errores de validación (app/errors.py)
- El manejador de RequestValidationError serializa exc.errors() con jsonable_encoder.
- Antes de serializar, recorre cada error y convierte a texto los valores de su
  clave "ctx" (por ejemplo, str(valor)), porque pueden contener objetos ValueError
  que jsonable_encoder no sabe serializar.
- Mantén el mismo formato de respuesta: {"error": {"codigo", "mensaje", "detalle"}}.
- No cambies el código HTTP (422).

Código de referencia:
    def _serializar_errores(errores):
        limpios = []
        for e in errores:
            e = dict(e)
            if "ctx" in e:
                e["ctx"] = {k: str(v) for k, v in e["ctx"].items()}
            limpios.append(e)
        return jsonable_encoder(limpios)

## 5. Pruebas (solo escribirlas, NO ejecutarlas)
Actualiza tests/test_agentes.py con:
- Una prueba que verifique que el resumen comercial no contiene las palabras
  "caducidad", "merma" ni "estancamiento" cuando el cliente falso no las devuelve.
- Una prueba que verifique que cada recomendación comercial contiene un número.
- Una prueba que verifique que el resumen de inventario indica "productos más"
  cuando hay más de 15 hallazgos.

## Entrega
Responde solo con la lista de archivos modificados y una descripción de cada cambio.
No pegues resultados de pruebas.

# 16. Prompt
# CORRECCIÓN: CIFRAS SOLO DE DATOS VERIFICADOS
# IMPORTANTE: SOLO MODIFICA ARCHIVOS. NO ejecutes pytest, uvicorn, pip ni comandos.
# NO hagas llamadas reales al modelo de IA.

## 1. Herramienta tendencia_ventas (app/ai/tools.py)
Su respuesta debe incluir:
- "dias_con_ventas": número de días distintos con ventas completadas en el periodo,
  contados en hora America/Bogota.
- "unidades_primer_periodo" y "unidades_segundo_periodo".
- "sin_datos_suficientes": true si dias_con_ventas < 7.

## 2. Recomendaciones del agente comercial (comercial_agent.py)
Las recomendaciones se construyen CON CÓDIGO, no las redacta el modelo.
Reglas:
- Para productos con variación negativa: "Revisar estrategia comercial o promoción
  para {producto} (variación de {variacion}%, de {unidades_primer_periodo} a
  {unidades_segundo_periodo} unidades)."
- Para productos sin datos suficientes: "Monitorear ventas de {producto} hasta
  completar al menos 7 días con datos (actualmente {dias_con_ventas} días)."
- Los valores entre llaves SOLO vienen del resultado de la tool. Nunca se calculan
  ni se escriben a mano.
- El modelo no participa en la lista de recomendaciones.

## 3. Resumen del modelo (comercial_agent.py)
- El modelo redacta solo el campo "resumen".
- Prohibido escribir cifras que no aparezcan en los hallazgos.
- Prohibido inventar días, unidades, porcentajes o causas.

## 4. Pruebas (solo escribirlas, NO ejecutarlas)
Actualiza tests/test_agentes.py:
- Con una tool que devuelve dias_con_ventas = 0 para un producto, la recomendación
  dice "actualmente 0 días" y no contiene otro número distinto de 0 para ese producto.
- Con un cliente falso que intente escribir una cifra inventada en la recomendación,
  la recomendación final no la contiene, porque se construye con código.
- Mantén las pruebas existentes.

## Entrega
Responde solo con la lista de archivos modificados y una descripción de cada cambio.
No pegues resultados de pruebas.

# 17. Prompt
# CORRECCIÓN: MISMA VENTANA EN ANÁLISIS Y RECOMENDACIONES
# IMPORTANTE: SOLO MODIFICA ARCHIVOS. NO ejecutes pytest, uvicorn, pip ni comandos.
# NO hagas llamadas reales al modelo de IA.

## 1. Herramienta tendencia_ventas (app/ai/tools.py)
- Debe recibir desde y hasta (fechas YYYY-MM-DD, zona America/Bogota).
- Calcula dias_con_ventas SOLO dentro de ese rango, no con una ventana fija de días.
- Elimina el valor por defecto de 60 días.

## 2. Agente comercial (app/ai/agents/comercial_agent.py)
- Pasa a tendencia_ventas el mismo desde y hasta que recibió el agente.
- Cada recomendación con cifra de días debe decir el periodo, por ejemplo:
  "Monitorear ventas de {producto} hasta completar al menos 7 días con datos
  (0 días con ventas entre {desde} y {hasta})."
- Los valores entre llaves solo vienen de la herramienta.

## 3. Pruebas (solo escribirlas, NO ejecutarlas)
Actualiza tests/test_agentes.py y tests/test_tools.py:
- tendencia_ventas con un rango que no contiene ventas devuelve dias_con_ventas = 0.
- Una venta fuera del rango no cuenta en dias_con_ventas.
- La recomendación incluye las fechas del periodo analizado.

## Entrega
Responde solo con la lista de archivos modificados y una descripción de cada cambio.
No pegues resultados de pruebas.

# 18. Prompt
# CONTEXTO
Continúas el proyecto "SuperMercado Nova". El backend FastAPI corre en
http://127.0.0.1:8000 y ya tiene estos endpoints:
- GET /sucursales
- GET /kpi/resumen?desde=YYYY-MM-DD&hasta=YYYY-MM-DD&sucursal_id=(opcional)
  Devuelve: { kpis: [ {nombre, definicion, formula, periodo:{desde,hasta},
  fuente:[...], valor (string), unidad} ], ventas_por_sucursal: [...],
  ventas_por_dia: [ {fecha, total_ventas, cantidad_ventas} ] }
- POST /chat, POST /agentes/inventario, POST /agentes/comercial, GET /agentes/logs
- Los errores llegan como {"error": {"codigo", "mensaje", "detalle"}}.

# IMPORTANTE: SOLO CREA Y MODIFICA ARCHIVOS
- NO ejecutes npm, node, pip, pytest, uvicorn ni ningún otro comando.
- El usuario instalará dependencias y ejecutará el proyecto manualmente.

# TAREA 1: CORS EN EL BACKEND
En backend/app/main.py agrega CORSMiddleware de fastapi.middleware.cors con
allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
allow_methods=["*"], allow_headers=["*"]. No cambies nada más.

# TAREA 2: FRONTEND (carpeta frontend/ en la raíz del proyecto)
Crea un proyecto con Vite + React + Tailwind CSS + Recharts:
- frontend/package.json con dependencias: react, react-dom, recharts, react-router-dom.
  Dev: vite, @vitejs/plugin-react, tailwindcss, postcss, autoprefixer.
- frontend/vite.config.js, frontend/index.html, frontend/tailwind.config.js,
  frontend/postcss.config.js, frontend/src/main.jsx, frontend/src/index.css.
- frontend/src/api/cliente.js: funciones para llamar al backend (una por endpoint)
  y una función que, si la respuesta no es OK, lanza un error con el mensaje
  de error.mensaje del backend.
- frontend/src/components/Layout.jsx: barra lateral con enlaces a Dashboard,
  Ventas, Inventario, Productos, Clientes, Proveedores, Chatbot y Agentes.
  Las rutas distintas de Dashboard muestran "Próximamente" (se completan en 4B y 4C).
- frontend/src/components/TarjetaKpi.jsx: muestra nombre, valor con unidad,
  y un botón "Ver detalle" que despliega definición, fórmula, periodo y fuente.
- frontend/src/pages/Dashboard.jsx: la pantalla principal (ver abajo).
- frontend/src/App.jsx: rutas con react-router-dom.

# DASHBOARD (pages/Dashboard.jsx)
Filtros arriba:
- Sucursal: lista desplegable cargada desde GET /sucursales, con opción "Todas".
- Desde y hasta: campos de fecha. Por defecto, desde = 2026-10-28 y hasta = 2026-11-26.
- Botón "Actualizar" que vuelve a consultar /kpi/resumen con esos filtros.

Tarjetas: una por cada KPI del arreglo "kpis", en cuadrícula de 3 columnas en
pantallas grandes. Los valores vienen como texto: conviértelos con Number().
Formatea "moneda" como pesos colombianos con Intl.NumberFormat("es-CO") sin decimales,
y "%" con un decimal.

Gráficos (mínimo dos):
- Línea: ventas_por_dia (fecha en eje X, total_ventas en eje Y).
- Barras: ventas_por_sucursal (nombre de sucursal en X, total_ventas en Y).

Interpretación breve: un bloque de texto generado con reglas simples en el código
(NO con IA), por ejemplo:
- "La sucursal con mayor venta es {nombre} con {total}."
- "El nivel de agotamiento es {valor}%: {n} pares producto-sucursal sin stock."
- "Hay {n} productos de baja rotación en los últimos 30 días."
Las cifras se toman de la respuesta del backend.

Explicación de agentes: un bloque fijo de texto que explique que el chatbot y los
agentes de inventario y comercial usan los mismos datos de este dashboard, y que sus
recomendaciones deben validarse por una persona.

Estados: mientras carga muestra "Cargando...". Si falla, muestra el mensaje del
backend en un recuadro rojo. Si no hay datos, muestra "No hay datos para este periodo".

# ESTILO
- Código sencillo y comentado en español. Sin librerías extra más allá de las listadas.
- Diseño limpio con Tailwind: tarjetas blancas con sombra, fondo gris claro.

# ENTREGA
Responde con:
- Árbol de archivos creados y modificados (solo nombres).
- Los comandos que el usuario debe ejecutar: cd frontend, npm install, npm run dev.
- Cualquier desviación, explicada.
No pegues resultados de pruebas porque no las ejecutaste.

# REFERENCIA VISUAL (dos imágenes adjuntas)
Úsalas solo como inspiración visual. No copies textos, nombres, marcas ni datos.

Imagen 1 (inventario): toma de ella la barra lateral con secciones, las tarjetas
de acceso rápido y el bloque de actividad reciente.
- Menú lateral con los módulos del proyecto: Dashboard, Ventas, Inventario,
  Productos, Clientes, Proveedores, Pedidos, Chatbot y Agentes.
- Acciones rápidas en el dashboard: Registrar venta, Ver inventario, Ver reporte.

Imagen 2 (analítica): toma de ella la fila de tarjetas de KPI, el gráfico de
línea grande y la tabla de ventas por región.
- Tarjetas de KPI en fila, con cifra grande y etiqueta pequeña.
- Gráfico de línea para ventas por día.
- Tabla "Ventas por sucursal" con nombre, ventas y cantidad de ventas.

NO incluyas: indicadores de variación porcentual, medidor de sesiones, embudo
de conversión, ni elementos que requieran datos que el backend no devuelve.

Paleta: define una sola paleta propia con variables de Tailwind (verde y azul
sobre fondo gris claro). Iconos de lucide-react. Textos en español propios.
Incluye en el README del frontend: "Diseño inspirado en referencias visuales
de Dribbble, sin copiar contenido."

# 19.Prompt
# CONTEXTO
Continúas el proyecto "SuperMercado Nova". El frontend está en frontend/ (React + Vite +
Tailwind + Recharts). El dashboard ya funciona. Existen: frontend/src/api/cliente.js,
frontend/src/components/Layout.jsx, frontend/src/App.jsx y frontend/src/pages/Dashboard.jsx.
Las secciones Ventas e Inventario hoy muestran "Próximamente".

# IMPORTANTE: SOLO CREA Y MODIFICA ARCHIVOS
- NO ejecutes npm, node, pip, pytest, uvicorn ni ningún otro comando.
- Antes de programar, lee estos archivos del backend para usar los nombres exactos de
  los campos: backend/app/routers/ventas.py, backend/app/routers/inventario.py,
  backend/app/routers/productos.py y backend/app/schemas/venta.py e inventario.py.

# ENDPOINTS DEL BACKEND (http://127.0.0.1:8000)
- GET /ventas: listado de ventas.
- POST /ventas: body {sucursal_id, cliente_id (opcional), items: [{producto_id, cantidad}]}.
  Respuesta 201 con la venta y sus detalles. Error 409 si no hay stock suficiente.
- POST /ventas/{id}/anular: solo ventas completadas. Error 409 si ya están anuladas.
- GET /inventario?sucursal_id=&bajo_minimo=true|false: producto, sucursal, cantidad,
  stock_minimo y bajo_minimo.
- PATCH /inventario/{id}/ajuste: body {cantidad_nueva (entero >= 0), motivo (texto)}.
- GET /productos, GET /clientes, GET /sucursales: listas con paginación skip y limit.
- Errores: {"error": {"codigo", "mensaje", "detalle"}}. Muestra error.mensaje al usuario.

# TAREA 1: CLIENTE API (frontend/src/api/cliente.js)
Agrega funciones: listarVentas, registrarVenta(datos), anularVenta(id),
listarInventario({sucursal_id, bajo_minimo}), ajustarInventario(id, datos),
listarProductos(), listarClientes(). Usa el mismo manejo de errores que ya existe.

# TAREA 2: VENTAS (frontend/src/pages/Ventas.jsx)
- Tabla con: número, fecha, sucursal, cliente ("Sin cliente" si no hay), total y estado.
- Fechas: el backend las entrega en UTC sin la letra Z. Antes de mostrarlas, agrega "Z"
  y formatéalas con Intl.DateTimeFormat("es-CO", { timeZone: "America/Bogota" }).
- Botón "Anular" solo en ventas completadas. Pide confirmación con window.confirm
  antes de llamar a anularVenta.
- Botón "Registrar venta" que abre un formulario:
  * Sucursal (lista de GET /sucursales, obligatoria).
  * Cliente (opcional, con opción "Sin cliente").
  * Productos: filas con producto (lista de GET /productos) y cantidad (entero mayor que 0).
    Botones para agregar y quitar filas. Al menos una fila.
  * Total estimado: suma de precio_venta × cantidad, solo como referencia. Aclara que
    el total final lo calcula el servidor.
  * Al enviar, llama a registrarVenta. Si responde bien, muestra "Venta #N registrada"
    y recarga la tabla. Si responde 409, muestra el mensaje del backend, por ejemplo
    "Stock insuficiente".
- Validaciones en el formulario antes de enviar: sucursal elegida, al menos un producto,
  cantidades enteras positivas, sin productos repetidos.

# TAREA 3: INVENTARIO (frontend/src/pages/Inventario.jsx)
- Filtros: sucursal (Todas o una específica) y casilla "Solo bajo mínimo".
- Tabla con: producto (nombre y SKU), sucursal, cantidad, stock mínimo y estado.
  Estado: "Agotado" si cantidad = 0 (rojo fuerte), "Bajo mínimo" si bajo_minimo es
  verdadero (naranja), "OK" en otro caso (verde).
- Botón "Ajustar" por fila: abre un formulario con cantidad nueva (entero >= 0) y motivo
  obligatorio. Al guardar, llama a ajustarInventario, cierra el formulario y recarga.
- Muestra el mensaje de error del backend si la operación falla.

# TAREA 4: RUTAS Y MENÚ
- En App.jsx, las rutas /ventas y /inventario deben apuntar a Ventas.jsx e Inventario.jsx.
- Productos, Clientes, Proveedores, Pedidos, Chatbot y Agentes siguen mostrando "Próximamente".

# ESTILO
- Mismo estilo del dashboard: tarjetas blancas, sombra suave, colores verde y azul.
- Textos en español. Código sencillo y comentado.
- No agregues librerías nuevas.

# ENTREGA
Responde solo con la lista de archivos creados o modificados y una descripción breve
de cada cambio. No pegues resultados de pruebas.

# 20. Prompt
# CONTEXTO
Continúas el proyecto "SuperMercado Nova". El backend (FastAPI) y el frontend (React, en
frontend/) ya funcionan para Dashboard, Ventas e Inventario.
Ya existen: frontend/src/api/cliente.js, Layout.jsx, App.jsx y las páginas Dashboard,
Ventas e Inventario.

# IMPORTANTE: SOLO CREA Y MODIFICA ARCHIVOS
- NO ejecutes npm, node, pip, pytest, uvicorn ni ningún otro comando.
- Antes de programar, lee estos archivos para usar los nombres y rutas exactos:
  backend/app/routers/productos.py, clientes.py, proveedores.py, pedidos.py,
  y sus esquemas en backend/app/schemas/.
- Usa solo endpoints que existan en esos routers. Si falta alguno, NO lo inventes:
  menciónalo en la entrega.

# TAREA 1: CLIENTE API (frontend/src/api/cliente.js)
Agrega funciones para productos, clientes, proveedores y pedidos: listar, crear,
actualizar, eliminar (o desactivar, según el router), y para pedidos: recibir y cancelar.
Usa el mismo manejo de errores que ya existe.

# TAREA 2: PRODUCTOS (frontend/src/pages/Productos.jsx)
- Tabla: SKU, nombre, categoría, proveedor, precio de venta, costo, stock mínimo, estado.
- Botón "Nuevo producto" y botón "Editar" por fila: abren un formulario modal con
  validaciones: nombre obligatorio, precio de venta mayor que costo, stock mínimo >= 0.
- Eliminar o desactivar según el backend. Si el backend responde 409, muestra su mensaje.
- Estado "Activo" o "Inactivo" con colores.

# TAREA 3: CLIENTES (frontend/src/pages/Clientes.jsx)
- Tabla: nombre, email, ciudad, fecha de registro.
- Crear y editar con formulario modal. Nombre obligatorio y email con formato válido.
- Eliminar: pide confirmación con window.confirm. Si el backend responde 409
  (el cliente tiene ventas), muestra el mensaje del backend.

# TAREA 4: PROVEEDORES (frontend/src/pages/Proveedores.jsx)
- Tabla: nombre, email, estado.
- Crear, editar y eliminar o desactivar según el backend, con las mismas validaciones
  de nombre y email que en clientes.

# TAREA 5: PEDIDOS (frontend/src/pages/Pedidos.jsx)
- Tabla: número, proveedor, sucursal, fecha de pedido, fecha esperada, fecha de entrega
  real, estado y acciones.
- Botón "Nuevo pedido": formulario con proveedor, sucursal, fecha esperada (no puede ser
  anterior a hoy) y líneas de producto. El desplegable de productos solo muestra los
  productos del proveedor elegido. Al menos una línea, cantidades enteras positivas.
- Acción "Recibir" solo en pedidos pendientes: pide fecha de entrega real (no futura).
- Acción "Cancelar" solo en pedidos pendientes, con confirmación.
- Muestra los errores 409 del backend tal cual.

# TAREA 6: RUTAS Y MENÚ
En App.jsx, las rutas /productos, /clientes, /proveedores y /pedidos deben apuntar
a sus nuevas páginas. El Chatbot y los Agentes siguen en "Próximamente".

# TAREA 7: AJUSTES MENORES EN EL BACKEND
a) backend/app/services/venta_service.py: el error de stock insuficiente debe incluir
   el nombre del producto, por ejemplo "Stock insuficiente de Aceite Vegetal Girasol 1L:
   disponible 0, solicitado 1". Mantén el código 409.
b) backend/app/services/inventario_service.py (o donde esté el ajuste): el campo referencia
   del movimiento debe ser "AJUSTE: " seguido del motivo. Revisa la longitud máxima de la
   columna referencia en el modelo y, si el motivo puede superarla, recórtalo al
   tamaño permitido.
c) Actualiza tests/test_ventas.py y tests/test_inventario*.py si aserciones dependen del
   texto anterior. Solo modifica las aserciones, sin ejecutar pruebas.

# ESTILO
- Mismo estilo de tarjetas y colores que el resto del proyecto.
- Textos en español. Código sencillo y comentado.
- No agregues librerías nuevas.

# ENTREGA
Responde con:
- Lista de archivos creados o modificados, con una línea por cambio.
- Endpoints que usaste y, si falta alguno, cuál.
- No pegues resultados de pruebas porque no las ejecutaste.

# 21. Prompt
# CONTEXTO
Continúas el proyecto "SuperMercado Nova". El frontend está en frontend/ (React + Vite +
Tailwind + Recharts). Existen: frontend/src/components/Layout.jsx,
frontend/src/pages/Dashboard.jsx, frontend/index.html y frontend/src/index.css.

# IMPORTANTE: SOLO CREA Y MODIFICA ARCHIVOS
- NO ejecutes npm, node, pip, pytest, uvicorn ni ningún otro comando.

# TAREA 0: GUARDAR EL LOGO
- Crea la carpeta frontend/public si no existe.
- Guarda la imagen adjunta en el chat como frontend/public/logo-nova.jpg.
  Copia el archivo tal cual, sin modificarlo ni redibujarlo.
- Si no puedes guardar el archivo binario, NO inventes un logo ni crees un SVG.
  Dilo explícitamente en la entrega para que el usuario lo copie a mano.

# TAREA 1: LOGO EN LA BARRA LATERAL
- En Layout.jsx, reemplaza el ícono actual por:
  <img src="/logo-nova.jpg" alt="Logo SuperMercado Nova" />
- El logo tiene fondo blanco. Colócalo dentro de un contenedor blanco redondeado
  (bg-white rounded-xl p-1) para que se vea bien sobre la barra oscura.
- Altura de unos 44 px. Junto al logo mantén "SuperMercado Nova" y debajo
  "ERP & Control de Operación".

# TAREA 2: PIE DE PÁGINA EN LA PARTE INFERIOR IZQUIERDA
- Al final de la barra lateral, anclado abajo (flex flex-col con mt-auto), agrega:
  * Línea 1, en negrita y pequeña: "Nova ERP v1.0"
  * Línea 2, pequeña y gris claro: "Fundamentos de Sistemas de Información"
- Busca en frontend/src cualquier texto "Ingeniería de Software" o "Ing. de Software"
  y reemplázalo por el texto correcto.

# TAREA 3: GRÁFICAS DEL DASHBOARD (Dashboard.jsx)
Problema actual: los ejes Y tienen límites fijos y se salen cuando cambia la sucursal.
- Quita cualquier dominio fijo del eje Y. Usa dominio automático con margen:
  domain={[0, (max) => Math.ceil(max * 1.1)]} en ambos gráficos.
- Línea de ventas por día:
  * Antes de graficar, rellena con total 0 los días sin ventas entre "desde" y "hasta".
  * Usa type="linear" para que la línea no se salga del recuadro.
  * El eje X muestra fechas cortas (dd/MM). Los tooltips muestran pesos colombianos.
- Gráfico de barras de ventas por sucursal:
  * Si solo hay una sucursal, muestra una barra con su nombre, con barSize de 80 como máximo.
  * Eje Y con dominio automático y formato de miles con puntos.

# TAREA 4: TÍTULO DEL NAVEGADOR
En frontend/index.html, el título debe ser "SuperMercado Nova ERP".

# ENTREGA
Responde con:
- La ruta donde quedó el logo, o el aviso si no se pudo guardar.
- La lista de archivos modificados, con una descripción breve de cada cambio.
No pegues resultados de pruebas.

# 22. Prompt
# CONTEXTO
Continúas el proyecto "SuperMercado Nova". El frontend está en frontend/ (React + Vite +
Tailwind + Recharts + lucide-react). El dashboard actual (frontend/src/pages/Dashboard.jsx)
funciona bien y el usuario quiere conservar su disposición: tarjetas de KPI arriba,
gráficos debajo y tabla de detalle al final. Mejora el estilo visual, no la lógica de datos.

# IMPORTANTE: SOLO CREA Y MODIFICA ARCHIVOS
- NO ejecutes npm, node, pip, pytest, uvicorn ni ningún otro comando.
- Antes de programar, lee backend/app/routers/inventario.py para conocer los campos de
  la respuesta de GET /inventario (cantidad, stock_minimo, bajo_minimo, etc.).
- No cambies las llamadas a /kpi/resumen, ni los filtros de sucursal, desde y hasta.

# TAREA 1: INDICADORES CIRCULARES (frontend/src/components/IndicadorCircular.jsx)
Para "Nivel de agotamiento", "Margen bruto" y "Cumplimiento de pedidos":
- Muestra un anillo (PieChart con innerRadius 38 y outerRadius 50) con el porcentaje
  al centro en negrita, y el nombre del indicador debajo.
- Color según umbral:
  * Agotamiento: <= 3 verde, <= 7 naranja, mayor a 7 rojo.
  * Margen bruto: >= 25 verde, >= 15 naranja, menor a 15 rojo.
  * Cumplimiento: >= 90 verde, >= 70 naranja, menor a 70 rojo.
- Conserva el botón "Ver detalle" de la tarjeta.

# TAREA 2: TARJETAS DE CIFRA
Para "Ventas totales", "Ticket promedio", "Productos de baja rotación" y "Clientes recurrentes":
- Cifra grande, etiqueta pequeña en mayúsculas y un ícono de lucide-react en color suave.
- Solo en "Ventas totales", una línea pequeña (sparkline) de fondo con ventas_por_dia.
- No inventes comparaciones con periodos anteriores.

# TAREA 3: TENDENCIA DE VENTAS (frontend/src/components/GraficaTendencia.jsx)
- AreaChart con degradado verde (linearGradient) bajo la línea.
- type="monotone", sin puntos visibles salvo al pasar el cursor (activeDot).
- Eje Y automático con formato compacto de pesos colombianos. Eje X en formato dd/MM.
- Rejilla horizontal suave, sin líneas verticales.
- Tooltip con fecha, total y cantidad de ventas.
- Conserva el relleno de días sin ventas con 0.

# TAREA 4: VENTAS POR SUCURSAL (frontend/src/components/GraficaSucursales.jsx)
- Barras con esquinas redondeadas (radius [8, 8, 0, 0]) en azul de la marca.
- Tooltip con total y cantidad de ventas.
- Debajo del gráfico, una lista con cada sucursal: nombre, participación en porcentaje
  (total de la sucursal / suma de todas) y una barra de progreso.

# TAREA 5: SALUD DEL INVENTARIO (frontend/src/components/SaludInventario.jsx)
- Donut grande con el porcentaje de productos OK en el filtro actual.
- Cálculo en el cliente, a partir de GET /inventario con sucursal_id si hay filtro:
  * Agotado: cantidad = 0.
  * Bajo mínimo: cantidad > 0 y cantidad < stock_minimo.
  * OK: el resto.
  * Porcentaje OK = OK / total * 100.
- Debajo del donut, tres filas con punto de color: OK (verde), Bajo mínimo (naranja),
  Agotado (rojo), cada una con cantidad y porcentaje.
- Ubícalo en una tarjeta junto a la tendencia, o en una fila propia si no cabe.

# TAREA 6: DISEÑO GENERAL
- Tarjetas con rounded-2xl, sombra suave y padding amplio.
- Títulos de sección en negrita, con un subtítulo gris.
- Paleta: azul marino #0f2a4a, verde #16a34a, naranja #f59e0b, rojo #dc2626.
  Define las variables en index.css o tailwind.config.js.
- En pantallas pequeñas, una sola columna.
- La tabla de detalle por sucursal se conserva al final, con mejor espaciado.

# TAREA 7: FORMATOS
- Moneda: Intl.NumberFormat("es-CO", { style: "currency", currency: "COP", maximumFractionDigits: 0 }).
- Ejes: notación compacta de Intl.NumberFormat("es-CO", { notation: "compact" }).

# ENTREGA
Responde con la lista de archivos creados o modificados y una descripción breve de cada cambio.
No pegues resultados de pruebas.

# 22. Prompt
# CONTEXTO
Continúas el proyecto "SuperMercado Nova". El frontend está en frontend/ (React + Vite +
Tailwind + lucide-react). Ya existen Dashboard, Ventas, Inventario, Productos, Clientes,
Proveedores y Pedidos. Las secciones Chatbot y Agentes siguen en "Próximamente".

Endpoints del backend (http://127.0.0.1:8000):
- POST /chat  body {pregunta}. Respuesta: {respuesta, tools_usadas: [str],
  resumen_resultados: [objeto]}.
- POST /agentes/inventario  body {sucursal_id (o null)}.
- POST /agentes/comercial   body {desde, hasta, sucursal_id (o null)}.
  Respuesta de ambos agentes: {agente, resumen, hallazgos: [str], recomendaciones: [str],
  tools_usadas: [str], generado_por_ia: true, aviso}.
- GET /agentes/logs?limite=20  lista de {id, agente, consulta, resumen_respuesta, fecha}.
  La fecha viene en UTC sin la letra Z.
- Errores: {"error": {"codigo", "mensaje", "detalle"}}. Códigos de IA:
  "servicio_ia_no_disponible", "cuota_ia_agotada", "servicio_ia_saturado".

# IMPORTANTE: SOLO CREA Y MODIFICA ARCHIVOS
- NO ejecutes npm, node, pip, pytest, uvicorn ni ningún otro comando.
- Antes de programar, lee backend/app/routers/chat.py y backend/app/routers/agentes.py
  para confirmar nombres de campos.

# TAREA 0: AJUSTE MENOR EN EL DASHBOARD
En Dashboard.jsx (o su componente de tarjetas), el sparkline de "Ventas totales" se
superpone con "Ver detalle". Dale una altura fija de 40 px en su propio contenedor,
con margen superior, y deja "Ver detalle" debajo, sin superposición.

# TAREA 1: API (frontend/src/api/cliente.js)
Agrega: enviarPregunta(pregunta), ejecutarAgenteInventario(sucursal_id),
ejecutarAgenteComercial({desde, hasta, sucursal_id}), listarLogsAgentes(limite).

# TAREA 2: CHATBOT (frontend/src/pages/Chatbot.jsx)
- Título "Asistente de Datos" y subtítulo "Respuestas basadas en los datos del sistema".
- Área de mensajes: burbujas del usuario a la derecha (verde) y del asistente a la
  izquierda (blanca con sombra).
- Debajo de cada respuesta del asistente:
  * Etiqueta pequeña "Generado por IA" en naranja.
  * Botón "Ver fuentes" que despliega las tools usadas y el resumen de resultados.
- Respuestas con saltos de línea: usa la clase whitespace-pre-line. Si aparecen
  asteriscos dobles (**texto**), conviértelos en negrita con un reemplazo simple.
- Tres sugerencias de preguntas como botones antes de la primera pregunta:
  "¿Qué productos tienen riesgo de agotamiento?", "¿Qué sucursal vende menos?",
  "¿Qué productos son de baja rotación?".
- Campo de texto con máximo 500 caracteres y botón Enviar. Enter envía.
- Mientras espera, muestra "Consultando los datos..." con animación simple.
- Errores: traduce el código de error a un mensaje claro:
  * servicio_ia_no_disponible: "El asistente no está disponible en este momento."
  * cuota_ia_agotada: "Se alcanzó el límite del servicio de IA. Intenta más tarde."
  * servicio_ia_saturado: "El servicio de IA está saturado. Intenta de nuevo en unos minutos."

# TAREA 3: AGENTES (frontend/src/pages/Agentes.jsx)
Título "Agentes Inteligentes" y subtítulo "Análisis automatizado de inventario y ventas".
Dos tarjetas, una al lado de la otra en pantallas grandes:

Agente de Inventario:
- Selector de sucursal (Todas o una específica).
- Botón "Ejecutar análisis".

Agente Comercial:
- Fechas desde y hasta (por defecto 2026-10-28 y 2026-11-26) y selector de sucursal.
- Botón "Ejecutar análisis".

Resultado de cada ejecución (debajo de la tarjeta correspondiente):
- Etiqueta "Generado por IA: requiere validación humana" en naranja.
- Resumen con saltos de línea respetados.
- Lista de hallazgos.
- Lista de recomendaciones, cada una con un ícono de lucide-react.
- Tools usadas, en texto pequeño.
- Mientras corre, muestra "Analizando datos..." y deshabilita el botón.

Historial de ejecuciones (al final de la página):
- Tabla con agente, fecha (convierte a America/Bogota agregando la Z antes de formatear)
  y el inicio de la consulta. Botón "Actualizar".

# TAREA 4: RUTAS Y MENÚ
En App.jsx, las rutas /chatbot y /agentes deben apuntar a Chatbot.jsx y Agentes.jsx.

# ESTILO
- Mismo estilo del dashboard: tarjetas rounded-2xl, sombra suave, paleta azul marino,
  verde y naranja.
- Textos en español. Código sencillo y comentado.
- No agregues librerías nuevas.

# ENTREGA
Responde con la lista de archivos creados o modificados y una descripción de cada cambio.
Indica qué endpoints usaste. No pegues resultados de pruebas.

# 23. Prompt
# CONTEXTO
Continúas el proyecto "SuperMercado Nova". El chatbot y los agentes ya funcionan.
Hay que corregir tres puntos: formato del texto de los agentes, coherencia del resumen
comercial y umbral de recomendación.

# IMPORTANTE: SOLO CREA Y MODIFICA ARCHIVOS
- NO ejecutes npm, node, pip, pytest, uvicorn ni ningún otro comando.

# TAREA 1: BACKEND, RESUMEN SIN ACCIONES (backend/app/ai/agents/comercial_agent.py)
- En el prompt que recibe el modelo, indica que solo debe resumir hallazgos.
  Prohibido escribir secciones de "acciones", "estrategias", "recomendaciones" o
  "sugerencias" en el campo resumen.
- Las recomendaciones salen SOLO de la lista "recomendaciones", generada por código.

# TAREA 2: BACKEND, UMBRAL DE RECOMENDACIÓN (comercial_agent.py)
- Genera una recomendación de tipo "Revisar estrategia" solo si la variación absoluta
  es mayor o igual a 10%. Usa una constante UMBRAL_VARIACION_RECOMENDACION = 10.
- Los productos con variación menor a 10% siguen en hallazgos, sin recomendación.
- Los productos sin datos suficientes mantienen su recomendación de monitoreo.

# TAREA 3: PRUEBAS (solo escribirlas, NO ejecutarlas)
Actualiza tests/test_agentes.py si alguna aserción depende de la cantidad de
recomendaciones o del texto anterior. Agrega una prueba: un producto con variación
de -0.92% no genera recomendación, y uno con -34.85% sí.

# TAREA 4: FRONTEND, FORMATO DE TEXTO (frontend/src/pages/Agentes.jsx)
Crea una función sencilla en el mismo archivo, sin librerías, que convierta el texto:
- Líneas que empiezan con "###" se muestran como título pequeño en negrita.
- Texto entre dobles asteriscos (**así**) se muestra en negrita.
- Líneas que empiezan con "* " o "- " se muestran como elementos de lista.
- Líneas "---" se muestran como separador horizontal.
- Los demás saltos de línea se respetan.
Usa esa función en el resumen de ambos agentes. No cambies el resto de la pantalla.

# TAREA 5: FRONTEND, CHATBOT (frontend/src/pages/Chatbot.jsx)
Usa la misma función de formato en las respuestas del asistente, para que el estilo
sea el mismo. Si ya funciona bien, déjala como está.

# ENTREGA
Responde con la lista de archivos modificados y una descripción de cada cambio.
Indica el valor del umbral. No pegues resultados de pruebas.

# 24. Prompt
# CORRECCIÓN: UNA RECOMENDACIÓN POR PRODUCTO
# IMPORTANTE: SOLO MODIFICA ARCHIVOS. NO ejecutes pytest, uvicorn, pip ni comandos.

## 1. Backend (backend/app/ai/agents/comercial_agent.py)
- Antes de agregar una recomendación, revisa si ese producto_id ya tiene una.
  Si ya la tiene, no la agregues de nuevo.
- Usa un conjunto (set) de producto_id ya recomendados para evitar duplicados.
- Ningún producto puede aparecer más de una vez en la lista "recomendaciones".
- Conserva el umbral de 10% (UMBRAL_VARIACION_RECOMENDACION) y la lógica actual.

## 2. Pruebas (solo escribirlas, NO ejecutarlas)
Actualiza tests/test_agentes.py si hace falta. Agrega una prueba: cuando un mismo
producto aparece en la lista de más vendidos y también en la de baja rotación, la
lista final de recomendaciones contiene solo una recomendación para ese producto.

## Entrega
Responde solo con la lista de archivos modificados y una descripción de cada cambio.
No pegues resultados de pruebas.

# 25. Prompt
# CONTEXTO
Continúas el proyecto "SuperMercado Nova". El backend (FastAPI + MySQL) y el frontend
(React + Vite) están completos. Falta preparar la documentación del repositorio.

# IMPORTANTE: SOLO CREA Y MODIFICA ARCHIVOS
- NO ejecutes npm, node, pip, pytest, uvicorn, git ni ningún otro comando.
- Lee antes los archivos reales del proyecto para que la documentación coincida con el código:
  backend/app/config.py, backend/app/main.py, backend/app/routers/, backend/app/models/,
  backend/app/services/kpi_service.py, backend/requirements.txt, frontend/package.json.

# INTEGRANTES DEL EQUIPO (usar exactamente estos nombres)
1. Samuel Castaño Arenas
2. Juan Manuel Moscoso Torres
3. Slleider David Rojas Aleman
4. Alejandro Toro Bueno

Asignatura: Fundamentos de Sistemas de Información
Institución: Universidad de Antioquia

# TAREA 1: README.md (raíz del proyecto)
Incluye, en este orden:
1. Nombre del proyecto y descripción breve: ERP para una cadena de supermercados ficticia.
   Aclara que todos los datos son ficticios.
2. Integrantes del equipo: tabla con nombre completo y el rol "Integrante", y debajo la
   asignatura y la institución indicadas arriba.
3. Funcionalidades: ventas, inventario, productos, clientes, proveedores, pedidos, dashboard
   con 7 KPI, chatbot con datos reales y dos agentes (Inventario y Comercial).
4. Arquitectura: diagrama en texto (frontend, backend, base de datos, API de Gemini) y
   una tabla con las tecnologías usadas y su justificación.
5. Requisitos: Python 3.11, Node.js LTS, MySQL 8.0 y una clave de Google AI Studio.
6. Instalación y ejecución paso a paso:
   - Backend: crear el entorno virtual, instalar requirements.txt, copiar .env.example a
     .env y completar los valores, ejecutar python seed.py, iniciar con uvicorn.
   - Frontend: entrar a frontend, npm install, npm run dev.
   - Verificación: http://127.0.0.1:8000/docs y http://localhost:5173.
7. Pruebas: python -m pytest -v desde backend, con TEST_DATABASE_URL configurada.
8. Uso de la aplicación: un recorrido corto por las pantallas.
9. Endpoints principales, en una tabla con método, ruta y descripción.
10. Uso de herramientas de IA durante el desarrollo: Google Antigravity para generar el
    código a partir de prompts, y el modelo Gemini dentro de la aplicación para el chatbot
    y los agentes. Remite a docs/historial_prompts.md.
11. Limitaciones conocidas: plan gratuito de Gemini con cuota limitada; datos ficticios;
    los agentes requieren validación humana; sin autenticación de usuarios.
12. Estructura del repositorio.
13. Autoría: sección "Equipo de desarrollo" con los cuatro integrantes.

# TAREA 2: .env.example (backend/.env.example)
Debe contener TODAS las variables que lee config.py, con valores de ejemplo sin secretos:
DATABASE_URL, TEST_DATABASE_URL, UMBRAL_BAJA_ROTACION, LLM_PROVIDER, GEMINI_API_KEY,
GEMINI_MODEL. Usa "CAMBIA_ESTA_CLAVE" o "tu_clave_aqui" en los valores sensibles.

# TAREA 3: .gitignore (raíz)
Verifica que ignore: .env, venv/, __pycache__/, .pytest_cache/, node_modules/, dist/,
*.db y cualquier archivo que contenga secretos. Agrega las líneas que falten.

# TAREA 4: docs/kpi.md
Para cada uno de los 7 KPI, una sección con: nombre, definición, fórmula, periodo de
análisis y fuente de datos (tablas usadas). Incluye la regla de baja rotación (10 unidades
en 30 días) y la regla del nivel de agotamiento (pares producto-sucursal activos).
Usa las definiciones reales de kpi_service.py.

# TAREA 5: docs/modelo_er.md
Diagrama entidad-relación en Mermaid con todas las tablas y sus relaciones, leído de
los modelos reales en backend/app/models/. Agrega una lista corta de decisiones de diseño
(por ejemplo: costo_unitario como snapshot en detalle_venta, trazabilidad con
movimiento_inventario y agente_log).

# TAREA 6: docs/equipo.md
Archivo corto con los cuatro integrantes, la asignatura y la institución, para usarlo
después en la portada del informe.

# TAREA 7: docs/historial_prompts.md
Revisa que el archivo exista. NO borres su contenido. Si tiene menos de 10 secciones,
agrega al final una nota: "Revisar que estén todos los prompts usados en el desarrollo."

# TAREA 8: SEGURIDAD
Busca en los archivos de documentación (README.md, docs/*, .env.example) cualquier
clave, contraseña o token real. Si encuentras uno, reemplázalo por un marcador y
repórtalo en la entrega.

# ENTREGA
Responde con:
- Lista de archivos creados o modificados, con una línea por cambio.
- Cualquier secreto que hayas encontrado y reemplazado.
- Cualquier desviación respecto a lo pedido, explicada.
No pegues resultados de pruebas porque no las ejecutaste.

# 26. Prompt
# CORRECCIÓN: EXPORTAR REPORTE CSV
# IMPORTANTE: SOLO MODIFICA ARCHIVOS. NO ejecutes npm, pip, pytest, uvicorn ni comandos.

Contexto: el endpoint GET /reportes/ventas.csv existe en backend/app/routers/reportes.py
y recibe los parámetros desde, hasta y sucursal_id (opcional). Devuelve un CSV con
encabezado venta_id, fecha, sucursal, cliente, producto, cantidad, precio_unitario,
subtotal, estado.

1. Backend (backend/app/routers/reportes.py): revisa que la respuesta incluya el
   encabezado Content-Disposition: attachment; filename="reporte_ventas.csv".
   Si no lo incluye, agrégalo. No cambies el contenido del CSV.

2. Frontend, botón "Ver reporte" del dashboard (frontend/src/pages/Dashboard.jsx):
   - Quita la navegación a /ventas.
   - Al pulsarlo, descarga el CSV usando los filtros actuales del dashboard
     (desde, hasta y sucursal_id, si no es "Todas las sucursales").
   - La URL se arma con la base del backend (http://127.0.0.1:8000) y los parámetros
     de la consulta. Si no hay sucursal seleccionada, no envíes sucursal_id.
   - Para la descarga usa un enlace temporal (<a> con href) que se hace clic por código.
   - Muestra un mensaje breve de confirmación en la pantalla.

3. Frontend, pantalla Ventas (frontend/src/pages/Ventas.jsx):
   - Agrega un botón "Exportar CSV" junto a "Actualizar", que descargue el reporte
     de las últimas 30 días, sin sucursal.

4. Mantén el estilo del resto del proyecto. No agregues librerías.

Entrega: lista de archivos modificados y una línea por cambio.
No pegues resultados de pruebas.

# 27. Prompt
# CORRECCIÓN: FORMATO DEL REPORTE CSV
# IMPORTANTE: SOLO MODIFICA ARCHIVOS. NO ejecutes comandos.

Archivo: backend/app/routers/reportes.py (y el servicio que lo genera, si existe).

1. Convierte la columna fecha de UTC a America/Bogota antes de escribirla, con el
   formato YYYY-MM-DD HH:MM:SS.
2. Usa punto y coma (;) como separador de columnas.
3. Escribe los montos (precio_unitario y subtotal) con coma decimal y dos decimales,
   sin separador de miles. Ejemplo: 11083,29.
4. Conserva el encabezado, el orden de las columnas y el BOM UTF-8.
5. Mantén las ventas anuladas en el reporte, con su estado.

No cambies el filtro de fechas ni los parámetros de la consulta.
Entrega: lista de archivos modificados y una línea por cambio.
No pegues resultados de pruebas.