from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.errors import register_exception_handlers
from app.routers import (
    agentes,
    categorias,
    chat,
    clientes,
    inventario,
    kpi,
    pedidos,
    productos,
    proveedores,
    reportes,
    sucursales,
    ventas,
)

app = FastAPI(title="SuperMercado Nova ERP", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(sucursales.router)
app.include_router(categorias.router)
app.include_router(proveedores.router)
app.include_router(productos.router)
app.include_router(clientes.router)
app.include_router(inventario.router)
app.include_router(ventas.router)
app.include_router(pedidos.router)
app.include_router(kpi.router)
app.include_router(reportes.router)
app.include_router(chat.router)
app.include_router(agentes.router)


@app.get("/health", tags=["Sistema"])
def health() -> dict[str, str]:
    return {"status": "ok"}
