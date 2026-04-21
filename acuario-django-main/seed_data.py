"""
Script para crear datos de prueba en la base de datos.
Ejecutar: python manage.py shell < seed_data.py
"""
from tienda.models import Categoria, Producto, Cliente, Venta, DetalleVenta, Gasto, GastoCategoria, CuentaPorCobrar, Deuda, CierreCaja, Urna
from datetime import date, timedelta
from django.db.models import Sum

print("=" * 60)
print("CREANDO DATOS DE PRUEBA")
print("=" * 60)

# ===== URNAS =====
print("\n📦 Creando Urnas...")
urna1 = Urna.objects.create(nombre="Urna 1 - Exhibición", litros=200)
urna2 = Urna.objects.create(nombre="Urna 2 - Cuarentena", litros=100)
urna3 = Urna.objects.create(nombre="Urna 3 - Crecimiento", litros=150)
print(f"✅ Creadas 3 urnas")

# ===== CATEGORÍAS =====
print("\n📂 Creando Categorías...")
cat_peces = Categoria.objects.create(nombre="Peces")
cat_plantas = Categoria.objects.create(nombre="Plantas acuáticas")
cat_accesorios = Categoria.objects.create(nombre="Accesorios y filtros")
cat_alimentos = Categoria.objects.create(nombre="Alimentos")
print(f"✅ Creadas 4 categorías")

# ===== PRODUCTOS =====
print("\n🐠 Creando Productos...")
prod1 = Producto.objects.create(
    nombre="Pez Oscar Rojo", categoria=cat_peces, precio=15000, stock=5,
    estado="DISPONIBLE", tipo="PEZ", naturaleza="AGRESIVA", tipo_agua="DULCE",
    ph_min=6.5, ph_max=7.5, temp_min=24, temp_max=28, litros_necesarios=100,
    descripcion="Pez tropical agresivo, requiere espacio amplio", urna=urna1
)
prod2 = Producto.objects.create(
    nombre="Betta Macho Azul", categoria=cat_peces, precio=8000, stock=8,
    estado="DISPONIBLE", tipo="PEZ", naturaleza="AGRESIVA", tipo_agua="DULCE",
    ph_min=6.5, ph_max=7.5, temp_min=24, temp_max=28, litros_necesarios=20,
    descripcion="Betta combativo, debe estar solo", urna=urna1
)
prod3 = Producto.objects.create(
    nombre="Planta Anubias", categoria=cat_plantas, precio=5000, stock=20,
    estado="DISPONIBLE", tipo="PLANT", naturaleza="NA", tipo_agua="DULCE",
    ph_min=6.0, ph_max=7.5, temp_min=22, temp_max=28, litros_necesarios=0,
    descripcion="Planta resistente ideal para principiantes"
)
prod4 = Producto.objects.create(
    nombre="Filtro Canister Eheim", categoria=cat_accesorios, precio=120000, stock=2,
    estado="DISPONIBLE", tipo="ACC", naturaleza="NA", tipo_agua="NA",
    descripcion="Filtro externo de alta capacidad"
)
prod5 = Producto.objects.create(
    nombre="Alimento Premium Tetra", categoria=cat_alimentos, precio=12000, stock=15,
    estado="DISPONIBLE", tipo="ACC", naturaleza="NA", tipo_agua="NA",
    descripcion="Alimento en pequeños pellets, 100g"
)
prod6 = Producto.objects.create(
    nombre="Guppy Multicolor", categoria=cat_peces, precio=3000, stock=30,
    estado="CRECIMIENTO", tipo="PEZ", naturaleza="PACIFICA", tipo_agua="DULCE",
    ph_min=6.8, ph_max=7.5, temp_min=23, temp_max=28, litros_necesarios=10,
    descripcion="Guppy en crecimiento, pronto disponible", urna=urna3,
    fecha_listo=date.today() + timedelta(days=7)
)
print(f"✅ Creados 6 productos (1 en crecimiento, 5 disponibles)")

# ===== CLIENTES =====
print("\n👥 Creando Clientes...")
cli1 = Cliente.objects.create(
    nombre="Juan García", rut="12345678-9", email="juan@email.com",
    telefonos=["912345678", "923456789"], direccion="Calle Principal 123, Santiago",
    notas="Cliente frecuente, paga al contado"
)
cli2 = Cliente.objects.create(
    nombre="María López", rut="98765432-1", email="maria@email.com",
    telefonos=["987654321"], direccion="Av. Central 456, Valparaíso",
    notas="Compradora ocasional"
)
cli3 = Cliente.objects.create(
    nombre="Empresa AcuaPro", rut="55555555-5", email="info@acuapro.cl",
    telefonos=["223334444", "223334445"], direccion="Polígono Industrial 789",
    notas="Cliente mayorista, compra a crédito"
)
print(f"✅ Creados 3 clientes")

# ===== VENTAS Y DETALLES =====
print("\n🛒 Creando Ventas...")
# Venta 1: Completada
carrito1 = [
    {"id": prod1.id, "nombre": prod1.nombre, "cantidad": 2, "precio": prod1.precio},
    {"id": prod2.id, "nombre": prod2.nombre, "cantidad": 1, "precio": prod2.precio},
]
total1 = (prod1.precio * 2) + (prod2.precio * 1)
venta1 = Venta.objects.create(
    cliente=cli1, cliente_nombre="Juan García", cliente_telefono="912345678",
    direccion_envio="Calle Principal 123", carrito=carrito1, total=total1,
    estado="COMPLETADA", numero_boleta=1
)
DetalleVenta.objects.create(venta=venta1, producto=prod1, cantidad=2, precio_historico=prod1.precio)
DetalleVenta.objects.create(venta=venta1, producto=prod2, cantidad=1, precio_historico=prod2.precio)

# Venta 2: Pendiente
carrito2 = [
    {"id": prod3.id, "nombre": prod3.nombre, "cantidad": 3, "precio": prod3.precio},
    {"id": prod4.id, "nombre": prod4.nombre, "cantidad": 1, "precio": prod4.precio},
]
total2 = (prod3.precio * 3) + (prod4.precio * 1)
venta2 = Venta.objects.create(
    cliente=cli2, cliente_nombre="María López", cliente_telefono="987654321",
    direccion_envio="Av. Central 456", carrito=carrito2, total=total2,
    estado="PENDIENTE", numero_boleta=2
)
DetalleVenta.objects.create(venta=venta2, producto=prod3, cantidad=3, precio_historico=prod3.precio)
DetalleVenta.objects.create(venta=venta2, producto=prod4, cantidad=1, precio_historico=prod4.precio)

# Venta 3: Cancelada
carrito3 = [
    {"id": prod5.id, "nombre": prod5.nombre, "cantidad": 5, "precio": prod5.precio},
]
total3 = prod5.precio * 5
venta3 = Venta.objects.create(
    cliente=cli3, cliente_nombre="AcuaPro", cliente_telefono="223334444",
    direccion_envio="Polígono Industrial 789", carrito=carrito3, total=total3,
    estado="CANCELADA", numero_boleta=3
)
DetalleVenta.objects.create(venta=venta3, producto=prod5, cantidad=5, precio_historico=prod5.precio)

print(f"✅ Creadas 3 ventas con detalles (1 completada, 1 pendiente, 1 cancelada)")

# ===== GASTOS =====
print("\n💰 Creando Gastos...")
cat_gasto1 = GastoCategoria.objects.create(nombre="Alimentación peces")
cat_gasto2 = GastoCategoria.objects.create(nombre="Energía eléctrica")
cat_gasto3 = GastoCategoria.objects.create(nombre="Arriendo local")

# Gasto COGS pagado
g1 = Gasto.objects.create(
    fecha=date.today() - timedelta(days=5), categoria=cat_gasto1, centro_costo="COGS",
    tipo="Alimento", proveedor="Distribuidor Acua", descripcion="Compra 50kg alimento peces",
    monto=250000, fecha_vencimiento=date.today() - timedelta(days=3),
    pagado=True, fecha_pago=date.today() - timedelta(days=3), frecuencia="MENSUAL"
)

# Gasto OPEX vencido
g2 = Gasto.objects.create(
    fecha=date.today() - timedelta(days=15), categoria=cat_gasto2, centro_costo="OPEX",
    tipo="Servicios", proveedor="Empresa Eléctrica", descripcion="Factura luz abril",
    monto=180000, fecha_vencimiento=date.today() - timedelta(days=8),
    pagado=False, frecuencia="MENSUAL"
)

# Gasto OPEX pendiente
g3 = Gasto.objects.create(
    fecha=date.today() - timedelta(days=2), categoria=cat_gasto3, centro_costo="OPEX",
    tipo="Arriendo", proveedor="Propietario", descripcion="Arriendo local mayo",
    monto=500000, fecha_vencimiento=date.today() + timedelta(days=10),
    pagado=False, frecuencia="MENSUAL"
)

# Gasto FIN (Deuda)
g4 = Gasto.objects.create(
    fecha=date.today(), categoria=None, centro_costo="FIN",
    tipo="Interés préstamo", proveedor="Banco", descripcion="Interés mensual línea de crédito",
    monto=45000, fecha_vencimiento=date.today() + timedelta(days=15),
    pagado=False, frecuencia="MENSUAL"
)

print(f"✅ Creados 4 gastos (1 pagado, 1 vencido, 1 pendiente, 1 financiero)")

# ===== CUENTAS POR COBRAR =====
print("\n📋 Creando Cuentas por Cobrar...")
# CxC pagada
cxc1 = CuentaPorCobrar.objects.create(
    venta=venta1, cliente=cli1, factura_numero="B-001",
    fecha_emision=date.today() - timedelta(days=10),
    fecha_vencimiento=date.today() - timedelta(days=3),
    monto=total1, saldo_restante=0, pagado=True,
    fecha_pago=date.today() - timedelta(days=2),
    descripcion="Peces para acuario"
)

# CxC pendiente
cxc2 = CuentaPorCobrar.objects.create(
    venta=venta2, cliente=cli2, factura_numero="B-002",
    fecha_emision=date.today() - timedelta(days=5),
    fecha_vencimiento=date.today() + timedelta(days=10),
    monto=total2, saldo_restante=total2, pagado=False,
    descripcion="Plantas y accesorios"
)

# CxC atrasada (vencida)
cxc3 = CuentaPorCobrar.objects.create(
    cliente=cli3, factura_numero="B-003",
    fecha_emision=date.today() - timedelta(days=20),
    fecha_vencimiento=date.today() - timedelta(days=5),
    monto=600000, saldo_restante=600000, pagado=False,
    descripcion="Orden mayorista alimentos"
)

print(f"✅ Creadas 3 cuentas por cobrar (1 pagada, 1 pendiente, 1 vencida)")

# ===== DEUDAS =====
print("\n📊 Creando Deudas...")
deuda1 = Deuda.objects.create(
    institucion="Banco FinanzaPro", monto_inicial=2000000,
    tasa_interes_anual=8.5, cuota_mensual=180000, plazo_meses=12,
    saldo_insoluto=1800000, estado="ACTIVA",
    fecha_inicio=date.today() - timedelta(days=60),
    notas="Línea de crédito para capital de trabajo"
)

deuda2 = Deuda.objects.create(
    institucion="Inversor Privado", monto_inicial=5000000,
    tasa_interes_anual=12.0, cuota_mensual=450000, plazo_meses=12,
    saldo_insoluto=4500000, estado="ACTIVA",
    fecha_inicio=date.today() - timedelta(days=30),
    fecha_ultimo_pago=date.today() - timedelta(days=5),
    notas="Préstamo para expansión del negocio"
)

deuda3 = Deuda.objects.create(
    institucion="Proveedores", monto_inicial=500000,
    tasa_interes_anual=0, cuota_mensual=0, plazo_meses=0,
    saldo_insoluto=250000, estado="ACTIVA",
    notas="Crédito con distribuidor por compra"
)

print(f"✅ Creadas 3 deudas (diferentes tasas y plazos)")

# ===== CIERRE DE CAJA =====
print("\n🏦 Creando Cierre de Caja...")
cierre = CierreCaja.objects.create(
    fecha=date.today(), ingresos=total1 + total2, gastos=250000,
    utilidad=(total1 + total2) - 250000,
    notas="Cierre del 15 de abril - día de pruebas"
)
print(f"✅ Cierre de caja creado")

# ===== RESUMEN =====
print("\n" + "=" * 60)
print("✅ DATOS DE PRUEBA CREADOS EXITOSAMENTE")
print("=" * 60)
print(f"""
📊 RESUMEN:
  - Urnas: 3
  - Categorías: 4
  - Productos: 6 (5 disponibles, 1 en crecimiento)
  - Clientes: 3
  - Ventas: 3 (1 completada, 1 pendiente, 1 cancelada)
  - Detalle Ventas: 5
  - Gastos: 4 (COGS, OPEX, FIN)
  - Categorías Gasto: 3
  - Cuentas por Cobrar: 3 (pagada, pendiente, vencida)
  - Deudas: 3 (diferentes tasas y montos)
  - Cierre de Caja: 1

🔗 RELACIONES PROBADAS:
  ✓ Productos ↔ Categorías ↔ Urnas
  ✓ Clientes ↔ Ventas ↔ DetalleVenta ↔ Productos
  ✓ Ventas ↔ CuentaPorCobrar
  ✓ Gastos ↔ GastoCategoria ↔ Centro de Costo
  ✓ Deudas ↔ Estados de Mora
  ✓ CierreCaja con Ingresos/Gastos

💻 Accede a:
  - Admin: http://localhost:8000/admin/ (admin/admin123)
  - Catálogo: http://localhost:8000/
  - Finanzas: http://localhost:8000/panel/finanzas/
""")
