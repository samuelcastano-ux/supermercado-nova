import argparse
import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import func, select

from app.database import Base, SessionLocal, engine
from app.models import (
    Categoria,
    Cliente,
    DetallePedido,
    DetalleVenta,
    Inventario,
    MovimientoInventario,
    PedidoProveedor,
    Producto,
    Proveedor,
    Sucursal,
    Venta,
)

SLOW_SELLER_IDS = (35, 36, 37, 38, 39, 40)


def round_money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def build_products_catalog() -> list[tuple[str, str, int, int]]:
    """Retorna 40 productos ficticios: (sku, nombre, idx_categoria, idx_proveedor)."""
    items = [
        # Lácteos (0)
        ("LAC-001", "Leche Entera Nova 1L", 0, 0),
        ("LAC-002", "Leche Deslactosada Nova 1L", 0, 0),
        ("LAC-003", "Yogur Natural 500g", 0, 0),
        ("LAC-004", "Queso Campesino 400g", 0, 0),
        ("LAC-005", "Mantequilla con Sal 250g", 0, 0),
        ("LAC-006", "Kumis Tradicional 1L", 0, 0),
        ("LAC-007", "Queso Mozzarella Tajado 250g", 0, 0),
        # Panadería (1)
        ("PAN-001", "Pan Tajado Integral 500g", 1, 1),
        ("PAN-002", "Pan Baguette Artesanal", 1, 1),
        ("PAN-003", "Croissant de Mantequilla x4", 1, 1),
        ("PAN-004", "Pandebono Horneado x6", 1, 1),
        ("PAN-005", "Tostadas Clásicas 200g", 1, 1),
        ("PAN-006", "Ponqué Casero Vainilla 400g", 1, 1),
        # Bebidas (2)
        ("BEB-001", "Agua Mineral Sin Gas 600ml", 2, 2),
        ("BEB-002", "Jugo de Naranja Natural 1L", 2, 2),
        ("BEB-003", "Gaseosa Cola 1.5L", 2, 2),
        ("BEB-004", "Té Helado Limón 500ml", 2, 2),
        ("BEB-005", "Café Molido Antioquia 500g", 2, 2),
        ("BEB-006", "Bebida Hidratante Frutas 500ml", 2, 2),
        ("BEB-007", "Cerveza Artesanal Rubia 330ml", 2, 2),
        # Aseo (3)
        ("ASE-001", "Detergente Líquido 2L", 3, 3),
        ("ASE-002", "Jabón de Baño Neutro x3", 3, 3),
        ("ASE-003", "Papel Higiénico Doble Hoja x12", 3, 3),
        ("ASE-004", "Limpiador Multiusos Lavanda 1L", 3, 3),
        ("ASE-005", "Lavaloza Líquido Limón 750ml", 3, 3),
        ("ASE-006", "Suavizante de Ropa 1.5L", 3, 3),
        ("ASE-007", "Desinfectante Cloro 1L", 3, 3),
        # Abarrotes (4)
        ("ABA-001", "Arroz Blanco Premium 1kg", 4, 4),
        ("ABA-002", "Frijol Bola Roja 500g", 4, 4),
        ("ABA-003", "Aceite Vegetal Girasol 1L", 4, 4),
        ("ABA-004", "Azúcar Morena 1kg", 4, 4),
        ("ABA-005", "Pasta Espagueti 500g", 4, 4),
        ("ABA-006", "Atún en Aceite 170g", 4, 4),
        ("ABA-007", "Sal Refinada 500g", 4, 4),
        # Frutas y verduras (5)
        ("FRU-001", "Banano Criollo 1kg", 5, 0),
        ("FRU-002", "Manzana Roja Importada 1kg", 5, 1),
        ("FRU-003", "Tomate Chonto 1kg", 5, 2),
        ("FRU-004", "Cebolla Cabezona Blanca 1kg", 5, 3),
        ("FRU-005", "Papa Capira 2kg", 5, 4),
        ("FRU-006", "Aguacate Hass 500g", 5, 0),
    ]
    return items


def seed_database(reset: bool = False) -> None:
    random.seed(42)
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as session:
        existing_sucursales = session.scalar(select(func.count(Sucursal.id))) or 0

    if existing_sucursales > 0:
        if not reset:
            respuesta = input(
                "La base de datos ya contiene datos. ¿Deseas borrarlos y volver a sembrar? (s/N): "
            ).strip().lower()
            if respuesta not in ("s", "si", "sí", "y", "yes"):
                print("Operación cancelada. No se modificaron los datos.")
                return

        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

    with SessionLocal() as session:
        now_utc = datetime.now(timezone.utc)

        # 1. Sucursales (3)
        sucursales = [
            Sucursal(nombre="Nova Centro", ciudad="Medellín", activa=True),
            Sucursal(nombre="Nova Norte", ciudad="Medellín", activa=True),
            Sucursal(nombre="Nova Sur", ciudad="Medellín", activa=True),
        ]
        session.add_all(sucursales)
        session.flush()

        # 2. Categorías (6)
        nombres_categorias = [
            "Lácteos",
            "Panadería",
            "Bebidas",
            "Aseo",
            "Abarrotes",
            "Frutas y verduras",
        ]
        categorias = [Categoria(nombre=n) for n in nombres_categorias]
        session.add_all(categorias)
        session.flush()

        # 3. Proveedores (5)
        proveedores = [
            Proveedor(nombre="Distribuidora Láctea del Valle", email="ventas@lacteavalle.example.com", activo=True),
            Proveedor(nombre="Panificadora Antioqueña S.A.", email="pedidos@panantioquia.example.com", activo=True),
            Proveedor(nombre="Bebidas y Refrescos del Norte", email="contacto@bebidasnorte.example.com", activo=True),
            Proveedor(nombre="Químicos y Aseo Hogar", email="comercial@aseohogar.example.com", activo=True),
            Proveedor(nombre="Granos y Abarrotes Central", email="ordenes@granoscentral.example.com", activo=True),
        ]
        session.add_all(proveedores)
        session.flush()

        # 4. Productos (40)
        productos: list[Producto] = []
        for sku, nombre, cat_idx, prov_idx in build_products_catalog():
            costo = Decimal(str(random.randint(2500, 18000)))
            margen = Decimal(str(round(random.uniform(0.20, 0.45), 2)))
            precio = round_money(costo * (Decimal("1.00") + margen))
            stock_min = random.randint(5, 20)
            productos.append(
                Producto(
                    sku=sku,
                    nombre=nombre,
                    categoria_id=categorias[cat_idx].id,
                    proveedor_id=proveedores[prov_idx].id,
                    precio_venta=precio,
                    costo_unitario=round_money(costo),
                    stock_minimo=stock_min,
                    activo=True,
                )
            )
        session.add_all(productos)
        session.flush()

        # 5. Inventario (40 productos x 3 sucursales = 120 registros)
        inventarios: list[Inventario] = []
        inventario_map: dict[tuple[int, int], Inventario] = {}
        for idx_s, sucursal in enumerate(sucursales):
            for idx_p, producto in enumerate(productos):
                # Algunos productos deliberadamente agotados o bajo mínimo
                if (idx_p + idx_s) % 15 == 0:
                    cantidad = 0
                elif (idx_p + idx_s) % 7 == 0:
                    cantidad = random.randint(1, max(1, producto.stock_minimo - 1))
                else:
                    cantidad = random.randint(producto.stock_minimo + 5, producto.stock_minimo + 80)

                inv = Inventario(
                    sucursal_id=sucursal.id,
                    producto_id=producto.id,
                    cantidad=cantidad,
                )
                inventarios.append(inv)
                inventario_map[(sucursal.id, producto.id)] = inv
        session.add_all(inventarios)
        session.flush()

        # 6. Clientes (150)
        nombres = [
            "Ana", "Carlos", "Sofía", "Mateo", "Valentina", "Sebastián",
            "Camila", "Juan", "Lucía", "Andrés", "Mariana", "Santiago",
            "Laura", "Daniel", "Paula",
        ]
        apellidos = [
            "Gómez", "Rodríguez", "Martínez", "López", "García",
            "Hernández", "Pérez", "Sánchez", "Ramírez", "Torres",
        ]
        ciudades = ["Medellín", "Envigado", "Bello", "Itagüí", "Sabaneta"]
        clientes: list[Cliente] = []
        for i in range(1, 151):
            nombre_completo = f"{random.choice(nombres)} {random.choice(apellidos)}"
            dias_registro = random.randint(90, 720)
            clientes.append(
                Cliente(
                    nombre=nombre_completo,
                    email=f"cliente{i:03d}@correo.example.com",
                    ciudad=random.choice(ciudades),
                    fecha_registro=now_utc - timedelta(days=dias_registro),
                )
            )
        session.add_all(clientes)
        session.flush()

        # 7. Ventas (~3000 en los últimos 90 días) + DetalleVenta + MovimientoInventario
        ventas: list[Venta] = []
        detalles_venta: list[DetalleVenta] = []
        movimientos: list[MovimientoInventario] = []
        slow_seller_ids: set[int] = {p.id for p in productos[-6:]}
        productos_normales = [p for p in productos if p.id not in slow_seller_ids]
        productos_lentos = [p for p in productos if p.id in slow_seller_ids]

        for v_idx in range(1, 3001):
            sucursal = random.choice(sucursales)
            cliente = random.choice(clientes) if random.random() < 0.85 else None
            dias_atras = random.randint(0, 89)
            minutos_dia = random.randint(0, 14 * 60)
            fecha_venta = (now_utc - timedelta(days=dias_atras)).replace(
                hour=7, minute=0, second=0, microsecond=0
            ) + timedelta(minutes=minutos_dia)
            estado = "completada" if random.random() < 0.97 else "anulada"

            num_items = random.randint(1, 4)
            productos_venta: list[Producto] = []
            vistos: set[int] = set()
            for _ in range(num_items):
                pool = productos_lentos if random.random() < 0.004 else productos_normales
                candidato = random.choice(pool)
                if candidato.id not in vistos:
                    vistos.add(candidato.id)
                    productos_venta.append(candidato)
            total_venta = Decimal("0.00")

            venta = Venta(
                sucursal_id=sucursal.id,
                cliente_id=cliente.id if cliente else None,
                fecha=fecha_venta,
                total=Decimal("0.00"),
                estado=estado,
            )
            session.add(venta)
            session.flush()

            for prod in productos_venta:
                qty = 1 if prod.id in slow_seller_ids else random.randint(1, 5)
                subtotal = round_money(prod.precio_venta * qty)
                total_venta += subtotal
                detalles_venta.append(
                    DetalleVenta(
                        venta_id=venta.id,
                        producto_id=prod.id,
                        cantidad=qty,
                        precio_unitario=prod.precio_venta,
                        costo_unitario=prod.costo_unitario,
                    )
                )
                if estado == "completada":
                    inv = inventario_map[(sucursal.id, prod.id)]
                    movimientos.append(
                        MovimientoInventario(
                            inventario_id=inv.id,
                            tipo="venta",
                            cantidad=-qty,
                            fecha=fecha_venta,
                            referencia=f"VENTA-{venta.id:05d}",
                        )
                    )

            venta.total = round_money(total_venta)
            ventas.append(venta)

        session.add_all(detalles_venta)

        # 8. Pedidos a proveedores (18 pedidos) + DetallePedido + Movimientos de reposición
        pedidos: list[PedidoProveedor] = []
        detalles_pedido: list[DetallePedido] = []

        for p_idx in range(1, 19):
            proveedor = random.choice(proveedores)
            sucursal = random.choice(sucursales)
            dias_atras = random.randint(5, 85)
            fecha_pedido = now_utc - timedelta(days=dias_atras)
            fecha_esperada = fecha_pedido + timedelta(days=random.randint(3, 7))

            if p_idx <= 12:
                estado = "entregado"
                # Algunos a tiempo, otros con retraso
                desfase = random.choice([-1, 0, 0, 2, 4])
                fecha_entrega_real = fecha_esperada + timedelta(days=desfase)
            elif p_idx <= 16:
                estado = "pendiente"
                fecha_entrega_real = None
            else:
                estado = "cancelado"
                fecha_entrega_real = None

            pedido = PedidoProveedor(
                proveedor_id=proveedor.id,
                sucursal_id=sucursal.id,
                fecha_pedido=fecha_pedido,
                fecha_esperada=fecha_esperada,
                fecha_entrega_real=fecha_entrega_real,
                estado=estado,
            )
            session.add(pedido)
            session.flush()
            pedidos.append(pedido)

            prods_prov = [pr for pr in productos if pr.proveedor_id == proveedor.id]
            seleccion = random.sample(prods_prov, min(len(prods_prov), random.randint(2, 4)))
            for prod in seleccion:
                qty = random.randint(20, 60)
                detalles_pedido.append(
                    DetallePedido(
                        pedido_id=pedido.id,
                        producto_id=prod.id,
                        cantidad=qty,
                    )
                )
                if estado == "entregado" and fecha_entrega_real is not None:
                    inv = inventario_map[(sucursal.id, prod.id)]
                    movimientos.append(
                        MovimientoInventario(
                            inventario_id=inv.id,
                            tipo="reposicion",
                            cantidad=qty,
                            fecha=fecha_entrega_real,
                            referencia=f"PEDIDO-{pedido.id:04d}",
                        )
                    )

        session.add_all(detalles_pedido)
        session.add_all(movimientos)
        session.commit()

        print("=== Resumen de carga inicial (seed) ===")
        print(f"sucursal:              {len(sucursales)}")
        print(f"categoria:             {len(categorias)}")
        print(f"proveedor:             {len(proveedores)}")
        print(f"producto:              {len(productos)}")
        print(f"inventario:            {len(inventarios)}")
        print(f"cliente:               {len(clientes)}")
        print(f"venta:                 {len(ventas)}")
        print(f"detalle_venta:         {len(detalles_venta)}")
        print(f"pedido_proveedor:      {len(pedidos)}")
        print(f"detalle_pedido:        {len(detalles_pedido)}")
        print(f"movimiento_inventario: {len(movimientos)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed reproducible para SuperMercado Nova")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Borra y recrea las tablas sin pedir confirmación",
    )
    args = parser.parse_args()
    seed_database(reset=args.reset)
