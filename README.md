# SuperMercado Nova ERP

Sistema de planificación de recursos empresariales (**ERP**) integral diseñado para una cadena de supermercados regional ficticia con múltiples sucursales en Colombia. Todos los datos, clientes, proveedores, ventas y cifras contenidos en la aplicación y en sus bases de datos son completamente **ficticios** y tienen propósitos estrictamente académicos y de demostración técnica.

---

## 1. Integrantes del Equipo

| Nombre Completo | Rol | Institución |
| :--- | :--- | :--- |
| **Samuel Castaño Arenas** | Integrante | Universidad de Antioquia |
| **Juan Manuel Moscoso Torres** | Integrante | Universidad de Antioquia |
| **Slleider David Rojas Aleman** | Integrante | Universidad de Antioquia |
| **Alejandro Toro Bueno** | Integrante | Universidad de Antioquia |

- **Asignatura:** Fundamentos de Sistemas de Información
- **Institución:** Universidad de Antioquia (UdeA)

---

## 2. Funcionalidades Principales

- **Gestión de Ventas:** Registro de ventas multi-producto en caja, validación atómica de existencias, cálculo automático de importes, descuento de inventario en tiempo real y anulación de ventas con reversión de stock.
- **Control de Inventario:** Monitoreo de stock físico por sucursal, alertas de productos bajo mínimo y agotados, y módulo de ajustes manuales de inventario con auditoría por motivo.
- **Catálogo de Productos:** Administración de artículos maestros (SKU único, nombre, categoría, proveedor, costo, precio de venta, stock mínimo y estado activo/inactivo).
- **Directorio de Clientes:** Registro y consulta de compradores frecuentes y su historial de consumo.
- **Proveedores y Suministros:** Administración de aliados comerciales y empresas distribuidoras.
- **Pedidos de Reabastecimiento:** Órdenes de compra a proveedores con filtrado dinámico de productos, control de fechas de entrega esperadas, recepción con ingreso automático a inventario y cancelación.
- **Dashboard Analítico (7 KPIs del Negocio):**
  1. *Ventas Totales* (COP)
  2. *Ticket Promedio* (COP)
  3. *Nivel de Agotamiento* (%) con semaforización
  4. *Productos de Baja Rotación* (regla de menos de 10 unidades vendidas en 30 días)
  5. *Margen Bruto* (%)
  6. *Cumplimiento de Pedidos a Proveedor* (%)
  7. *Clientes Recurrentes* (compradores con más de 1 compra)
  - Gráficas interactivas con Recharts: área degradada de tendencia diaria y barras de ventas por sucursal con porcentaje de participación, además de un widget donut de salud del inventario.
- **Chatbot Asistente de Datos:** Interfaz conversacional con Inteligencia Artificial que utiliza *Tool Calling* de solo lectura sobre MySQL para responder preguntas complejas del negocio sin inventar cifras.
- **Agentes Autónomos:**
  - *Agente de Inventario:* Identifica quiebres de stock, calcula brechas y prioriza pedidos de reposición por criticidad.
  - *Agente Comercial:* Analiza tendencias de ventas en periodos definidos y genera recomendaciones accionables por código (umbral >= 10%).

---

## 3. Arquitectura del Sistema

### Diagrama General

```text
┌─────────────────────────────────────────────────────────────┐
│                 Frontend Web (React + Vite)                 │
│      Tailwind CSS + Recharts + React Router + Lucide        │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP / JSON (REST API)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 Backend API (FastAPI Python)                │
│    Routers + Schemas (Pydantic v2) + Services + ORM         │
└───────────────┬─────────────────────────────┬───────────────┘
                │ SQLAlchemy 2.0 (PyMySQL)    │ Function Calling
                ▼                             ▼
┌──────────────────────────────┐ ┌────────────────────────────┐
│      Base de Datos MySQL     │ │   Google AI Studio API     │
│       MySQL 8.0 (InnoDB)     │ │ (Gemini 3.5 Flash Lite)    │
└──────────────────────────────┘ └────────────────────────────┘
```

### Justificación Tecnológica

| Componente | Tecnología | Justificación |
| :--- | :--- | :--- |
| **Frontend** | React 18 + Vite | Rendimiento óptimo, compilación instantánea, modularidad mediante componentes reutilizables y tipado reactivo. |
| **Estilos** | Tailwind CSS | Diseño utilitario limpio, responsivo y coherente con las especificaciones de diseño sin sobrecarga de CSS. |
| **Visualización** | Recharts | Renderizado declarativo de gráficas SVG fluidas (área, barras, donuts y sparklines). |
| **Backend** | FastAPI (Python 3.11) | Framework asíncrono de alto rendimiento, documentación interactiva OpenAPI automática y tipado estricto con Pydantic. |
| **Acceso a Datos** | SQLAlchemy 2.0 | ORM estándar de la industria que previene inyecciones SQL y garantiza consistencia transaccional y bloqueos pesimistas (`with_for_update`). |
| **Base de Datos** | MySQL 8.0 | Motor relacional robusto con soporte nativo de transacciones ACID (`InnoDB`) y juego de caracteres `utf8mb4`. |
| **Inteligencia Artificial** | Google GenAI SDK (`gemini-3.5-flash-lite`) | Modelo multimodal y conversacional rápido con soporte nativo de llamadas a funciones (*Function Calling* / *Tool Calling*). |

---

## 4. Requisitos del Sistema

- **Python:** 3.11 o superior.
- **Node.js:** Versión LTS (v18 o superior) y gestor `npm`.
- **MySQL Server:** 8.0 o superior en ejecución local o remota.
- **Google AI Studio API Key:** Clave de acceso para el modelo Gemini (`GEMINI_API_KEY`).

---

## 5. Instalación y Ejecución Paso a Paso

### 5.0 Preparar la base de datos MySQL

Antes de instalar las dependencias o ejecutar el backend, se debe inicializar la base de datos y su usuario en **MySQL Workbench** conectado con un usuario administrador (`root`):

```sql
CREATE DATABASE IF NOT EXISTS supermercado_nova CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS supermercado_nova_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'nova_app'@'localhost' IDENTIFIED BY 'CAMBIA_ESTA_CLAVE';
GRANT ALL PRIVILEGES ON supermercado_nova.* TO 'nova_app'@'localhost';
GRANT ALL PRIVILEGES ON supermercado_nova_test.* TO 'nova_app'@'localhost';
FLUSH PRIVILEGES;
```

> La contraseña elegida (`CAMBIA_ESTA_CLAVE`) debe escribirse en el archivo `.env`, nunca en el repositorio.

### 5.1 Configuración del Backend

1. **Abrir una terminal y navegar al directorio del backend:**
   ```bash
   cd backend
   ```

2. **Crear y activar el entorno virtual:**
   - En Windows (PowerShell):
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - En Linux / macOS:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno:**
   Copie el archivo `.env.example` como `.env`:
   ```bash
   cp .env.example .env
   ```
   Edite el archivo `.env` configurando las credenciales de conexión a MySQL y su clave de Gemini:
   ```env
   DATABASE_URL=mysql+pymysql://usuario:contraseña@127.0.0.1:3306/supermercado_nova
   TEST_DATABASE_URL=mysql+pymysql://usuario:contraseña@127.0.0.1:3306/supermercado_nova_test
   UMBRAL_BAJA_ROTACION=10
   LLM_PROVIDER=gemini
   GEMINI_API_KEY=tu_clave_de_gemini_aqui
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```

5. **Poblar la base de datos con datos de prueba:**
   ```bash
   python seed.py --reset
   ```
   *Advertencia: --reset borra todos los datos de la base indicada en DATABASE_URL. Para pruebas usa la base supermercado_nova_test.*

6. **Iniciar el servidor backend:**
   ```bash
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

---

### 5.2 Configuración del Frontend

1. **Abrir una nueva terminal y entrar al directorio del frontend:**
   ```bash
   cd frontend
   ```

2. **Instalar paquetes de Node.js:**
   ```bash
   npm install
   ```

3. **Iniciar el servidor de desarrollo:**
   ```bash
   npm run dev
   ```

---

### 5.3 Verificación de la Instalación

- **Frontend en el navegador:** [http://localhost:5173](http://localhost:5173)
- **Documentación interactiva Swagger UI del Backend:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Endpoint de salud:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

---

## 6. Ejecución de Pruebas Automatizadas

El proyecto cuenta con una batería integral de pruebas unitarias y de integración que validan modelos, transacciones, cálculos de KPIs y agentes IA con clientes simulados (mocks) sin costo de cuota real.

Para ejecutarlas, desde la carpeta `backend/` con el entorno virtual activo:

```bash
python -m pytest -v
```

*(Asegúrese de tener configurada la variable `TEST_DATABASE_URL` en su archivo `.env` apuntando a una base de datos de pruebas).*

---

## 7. Recorrido por la Aplicación

- **Dashboard General (`/`):** Vista ejecutiva con filtros por fecha y sucursal. Expone los 7 KPIs del negocio, gráficas de tendencia diaria de ingresos, barras comparativas por sucursal con participación porcentual, indicador de salud del inventario y resumen interpretativo.
- **Módulo de Ventas (`/ventas`):** Historial de las 100 ventas más recientes, con su estado, estado de la transacción y modal de registro de ventas con validación en caliente de stock disponible. Permite la anulación controlada de ventas.
- **Control de Inventario (`/inventario`):** Visualización de existencias por sucursal, alertas visuales según nivel de criticidad (Agotado, Bajo Mínimo, OK) y modal para registrar ajustes de auditoría con motivo.
- **Catálogo de Productos (`/productos`):** Administración de referencias de productos, vinculación a categorías y proveedores, precios de venta, costos y umbrales de stock mínimo.
- **Directorio de Clientes (`/clientes`):** Consulta, alta y edición de clientes frecuentes con validación de correos y ciudad.
- **Directorio de Proveedores (`/proveedores`):** Registro de empresas suministradoras y control de estado activo/inactivo.
- **Órdenes de Compra (`/pedidos`):** Generación de pedidos a proveedores restringiendo los artículos a su respectivo catálogo, recepción de mercancías con aumento directo de inventario y cancelación de órdenes pendientes.
- **Asistente de Datos con IA (`/chat`):** Chatbot conectado en tiempo real al ERP mediante *Tool Calling* de solo lectura sobre MySQL para resolver consultas de gestión con transparencia en las fuentes consultadas.
- **Agentes Inteligentes (`/agentes`):** Plataforma de ejecución de agentes autónomos de Inventario y Comercial, diagnóstico automatizado en lenguaje claro con recomendaciones operativas y tabla de auditoría histórica (`agente_log`).

---

## 8. Endpoints Principales de la API

| Método | Ruta | Descripción |
| :--- | :--- | :--- |
| `GET` | `/health` | Chequeo de operatividad del servicio. |
| `GET` | `/kpi/resumen` | Consulta consolidada de los 7 KPIs del negocio, ventas por día y por sucursal. |
| `GET` | `/reportes/ventas.csv` | Descarga el reporte de ventas en CSV. Parámetros: desde, hasta y sucursal_id (opcional). |
| `GET` | `/sucursales` | Lista las sucursales. |
| `GET` | `/categorias` | Lista las categorías de productos. |
| `GET` | `/proveedores` | Lista los proveedores. |
| `GET` | `/ventas` | Listado paginado de ventas completadas y anuladas. |
| `POST` | `/ventas` | Registra una nueva venta validando disponibilidad física de existencias. |
| `POST` | `/ventas/{id}/anular` | Anula una venta completada y reintegra las unidades al inventario. |
| `GET` | `/inventario` | Consulta de existencias con filtros por sucursal y estado bajo mínimo. |
| `PATCH`| `/inventario/{id}/ajuste` | Aplica un ajuste físico de existencias con registro de auditoría en movimientos. |
| `GET` | `/productos` | Lista el catálogo de productos con paginación. |
| `POST` | `/productos` | Crea un nuevo producto en el catálogo maestro. |
| `PUT` | `/productos/{id}` | Actualiza datos comerciales o técnicos de un producto. |
| `DELETE`| `/productos/{id}` | Desactiva o elimina un producto según sus referencias históricas. |
| `GET` | `/pedidos` | Lista las órdenes de compra a proveedores. |
| `POST` | `/pedidos` | Crea un pedido de reabastecimiento a un proveedor. |
| `POST` | `/pedidos/{id}/recibir` | Registra la entrega real y carga las unidades al inventario de la sucursal. |
| `POST` | `/pedidos/{id}/cancelar`| Cancela un pedido que se encuentre pendiente. |
| `POST` | `/chat` | Endpoint del chatbot conversacional con Function Calling. |
| `POST` | `/agentes/inventario` | Ejecuta el análisis autónomo de rotación y reposición de inventario. |
| `POST` | `/agentes/comercial` | Ejecuta el análisis comercial de tendencias de venta en un periodo. |
| `GET` | `/agentes/logs` | Consulta el historial de ejecuciones y diagnósticos de los agentes. |

Esta es una lista de los endpoints principales. La documentación completa está disponible en /docs.

---

## 9. Uso de Herramientas de Inteligencia Artificial

Durante el ciclo de desarrollo de este proyecto se empleó la herramienta **Google Antigravity** como asistente de ingeniería de software para la generación, refactorización y prueba iterativa de código basada en prompts sistemáticos.

- **Historial Completo de Prompts:** En [docs/historial_prompts.md](docs/historial_prompts.md) se encuentra documentada la secuencia cronológica de prompts y directrices técnicas empleadas durante las fases de diseño y construcción.
- **IA en Tiempo de Ejecución:** La aplicación integra directamente el modelo `gemini-3.5-flash-lite` mediante la librería oficial `google-genai` para habilitar el Asistente de Datos (`/chat`) y los Agentes Autónomos (`/agentes`). El modelo se configura con la variable `GEMINI_MODEL` en el archivo `.env`. La IA está acotada estrictamente a herramientas de solo lectura sobre la base de datos y sus recomendaciones operativas son construidas y validadas mediante reglas deterministas de código.

---

## 10. Limitaciones Conocidas

1. **Cuota de la API de Gemini:** El sistema utiliza la capa gratuita de Google AI Studio, la cual posee límites de solicitudes por minuto y por día (errores `429` manejados como `503 cuota_ia_agotada`).
2. **Naturaleza de los Datos:** Todos los registros, ventas, pedidos y clientes son ficticios y fueron generados sintéticamente para pruebas de software.
3. **Validación Humana Obligatoria:** Los diagnósticos de los agentes inteligentes y las sugerencias de compra son orientativas y deben ser siempre supervisadas y autorizadas por el personal de la empresa.
4. **Autenticación y Autorización:** La versión académica actual no implementa control de sesiones por usuario ni roles (RBAC) en el frontend/backend.
5. **URL del backend fija:** el frontend apunta a http://127.0.0.1:8000. Para otro entorno se configura la variable VITE_API_URL en frontend/.env.

---

## 11. Estructura del Repositorio

```text
supermercado-nova/
├── README.md                      # Documentación principal del proyecto
├── .gitignore                     # Exclusión de archivos sensibles y temporales
├── backend/
│   ├── requirements.txt           # Dependencias de Python
│   ├── .env.example               # Plantilla de variables de entorno
│   ├── seed.py                    # Script de población reproducible de datos
│   ├── app/
│   │   ├── main.py                # Entrada de FastAPI, CORS y routers
│   │   ├── config.py              # Configuración y variables Pydantic
│   │   ├── database.py            # Motor SQLAlchemy y sesión
│   │   ├── errors.py              # Jerarquía uniforme de excepciones y respuestas HTTP
│   │   ├── models/                # Modelos ORM (Venta, Producto, Inventario, etc.)
│   │   ├── schemas/               # Esquemas Pydantic v2 de entrada y salida
│   │   ├── routers/               # Endpoints REST (ventas, inventario, kpi, chat...)
│   │   ├── services/              # Lógica de negocio, transacciones y KPIs
│   │   └── ai/                    # Integración con Gemini, tools y agentes autónomos
│   └── tests/                     # Suite de pruebas automatizadas con pytest
├── frontend/
│   ├── package.json               # Dependencias de React y scripts
│   ├── vite.config.js             # Configuración de Vite
│   ├── tailwind.config.js         # Configuración y paleta de Tailwind
│   ├── public/
│   │   └── logo-nova.jpg          # Isologo oficial del sistema
│   └── src/
│       ├── main.jsx               # Montaje de la aplicación React
│       ├── App.jsx                # Enrutador principal (React Router)
│       ├── api/cliente.js         # Cliente HTTP centralizado
│       ├── components/            # Layout, gráficas y widgets analíticos
│       └── pages/                 # Vistas (Dashboard, Ventas, Inventario, etc.)
└── docs/
    ├── equipo.md                  # Integrantes y ficha académica
    ├── kpi.md                     # Documentación matemática y operativa de los 7 KPIs
    ├── modelo_er.md               # Diagrama Mermaid y decisiones de base de datos
    └── historial_prompts.md       # Bitácora cronológica de prompts de desarrollo
```

---

## 12. Equipo de Desarrollo

Proyecto desarrollado por:
- **Samuel Castaño Arenas**
- **Juan Manuel Moscoso Torres**
- **Slleider David Rojas Aleman**
- **Alejandro Toro Bueno**

*Universidad de Antioquia - Fundamentos de Sistemas de Información (2026).*
