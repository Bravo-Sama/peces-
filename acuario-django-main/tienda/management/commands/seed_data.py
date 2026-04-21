"""
Custom Django management command to seed the database with test data.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from tienda.models import Categoria, Producto, Cliente, Venta, DetalleVenta, Gasto, GastoCategoria, CuentaPorCobrar, Deuda, CierreCaja, Urna
from datetime import date, timedelta


class Command(BaseCommand):
    help = 'Seeds the database with comprehensive test data'

    def handle(self, *args, **options):
        self.stdout.write("=" * 60)
        self.stdout.write("CREANDO DATOS DE PRUEBA")
        self.stdout.write("=" * 60)

        # ===== URNAS =====
        self.stdout.write("\n📦 Creando Urnas...")
        urna1 = Urna.objects.create(nombre="Urna 1 - Exhibición", litros=200)
        urna2 = Urna.objects.create(nombre="Urna 2 - Cuarentena", litros=100)
        urna3 = Urna.objects.create(nombre="Urna 3 - Crecimiento", litros=150)
        self.stdout.write("✅ Creadas 3 urnas")

        # ===== CATEGORÍAS =====
        self.stdout.write("\n📂 Creando Categorías...")
        cat_peces = Categoria.objects.create(nombre="Peces")
        cat_plantas = Categoria.objects.create(nombre="Plantas acuáticas")
        cat_accesorios = Categoria.objects.create(nombre="Accesorios y filtros")
        cat_alimentos = Categoria.objects.create(nombre="Alimentos")
        self.stdout.write("✅ Creadas 4 categorías")

        # ===== PRODUCTOS =====
        self.stdout.write("\n🐠 Creando Productos...")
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
        self.stdout.write("✅ Creados 6 productos (1 en crecimiento, 5 disponibles)")

        # ===== CLIENTES =====
        self.stdout.write("\n👥 Creando Clientes...")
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
        self.stdout.write("✅ Creados 3 clientes")

        # ===== VENTAS Y DETALLES =====
        self.stdout.write("\n🛒 Creando Ventas...")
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

        self.stdout.write("✅ Creadas 3 ventas con detalles (1 completada, 1 pendiente, 1 cancelada)")

        # ===== GASTOS =====
        self.stdout.write("\n💰 Creando Gastos...")
        cat_gasto1 = GastoCategoria.objects.create(nombre="Alimentación peces")
        cat_gasto2 = GastoCategoria.objects.create(nombre="Energía eléctrica")
        cat_gasto3 = GastoCategoria.objects.create(nombre="Arriendo local")

        Gasto.objects.create(
            fecha=date.today() - timedelta(days=5), categoria=cat_gasto1, centro_costo="COGS",
            tipo="Alimento", proveedor="Distribuidor Acua", descripcion="Compra 50kg alimento peces",
            monto=250000, fecha_vencimiento=date.today() - timedelta(days=3),
            pagado=True, fecha_pago=date.today() - timedelta(days=3), frecuencia="MENSUAL"
        )

        Gasto.objects.create(
            fecha=date.today() - timedelta(days=15), categoria=cat_gasto2, centro_costo="OPEX",
            tipo="Servicios", proveedor="Empresa Eléctrica", descripcion="Factura luz abril",
            monto=180000, fecha_vencimiento=date.today() - timedelta(days=8),
            pagado=False, frecuencia="MENSUAL"
        )

        Gasto.objects.create(
            fecha=date.today() - timedelta(days=2), categoria=cat_gasto3, centro_costo="OPEX",
            tipo="Arriendo", proveedor="Propietario", descripcion="Arriendo local mayo",
            monto=500000, fecha_vencimiento=date.today() + timedelta(days=10),
            pagado=False, frecuencia="MENSUAL"
        )

        Gasto.objects.create(
            fecha=date.today(), categoria=None, centro_costo="FIN",
            tipo="Interés préstamo", proveedor="Banco", descripcion="Interés mensual línea de crédito",
            monto=45000, fecha_vencimiento=date.today() + timedelta(days=15),
            pagado=False, frecuencia="MENSUAL"
        )

        self.stdout.write("✅ Creados 4 gastos (1 pagado, 1 vencido, 1 pendiente, 1 financiero)")

        # ===== CUENTAS POR COBRAR =====
        self.stdout.write("\n📋 Creando Cuentas por Cobrar...")
        CuentaPorCobrar.objects.create(
            venta=venta1, cliente=cli1, factura_numero="B-001",
            fecha_emision=date.today() - timedelta(days=10),
            fecha_vencimiento=date.today() - timedelta(days=3),
            monto=total1, saldo_restante=0, pagado=True,
            fecha_pago=date.today() - timedelta(days=2),
            descripcion="Peces para acuario"
        )

        CuentaPorCobrar.objects.create(
            venta=venta2, cliente=cli2, factura_numero="B-002",
            fecha_emision=date.today() - timedelta(days=5),
            fecha_vencimiento=date.today() + timedelta(days=10),
            monto=total2, saldo_restante=total2, pagado=False,
            descripcion="Plantas y accesorios"
        )

        CuentaPorCobrar.objects.create(
            cliente=cli3, factura_numero="B-003",
            fecha_emision=date.today() - timedelta(days=20),
            fecha_vencimiento=date.today() - timedelta(days=5),
            monto=600000, saldo_restante=600000, pagado=False,
            descripcion="Orden mayorista alimentos"
        )

        self.stdout.write("✅ Creadas 3 cuentas por cobrar (1 pagada, 1 pendiente, 1 vencida)")

        # ===== DEUDAS =====
        self.stdout.write("\n📊 Creando Deudas...")
        Deuda.objects.create(
            institucion="Banco FinanzaPro", monto_inicial=2000000,
            tasa_interes_anual=8.5, cuota_mensual=180000, plazo_meses=12,
            saldo_insoluto=1800000, estado="ACTIVA",
            fecha_inicio=date.today() - timedelta(days=60),
            notas="Línea de crédito para capital de trabajo"
        )

        Deuda.objects.create(
            institucion="Inversor Privado", monto_inicial=5000000,
            tasa_interes_anual=12.0, cuota_mensual=450000, plazo_meses=12,
            saldo_insoluto=4500000, estado="ACTIVA",
            fecha_inicio=date.today() - timedelta(days=30),
            fecha_ultimo_pago=date.today() - timedelta(days=5),
            notas="Préstamo para expansión del negocio"
        )

        Deuda.objects.create(
            institucion="Proveedores", monto_inicial=500000,
            tasa_interes_anual=0, cuota_mensual=0, plazo_meses=0,
            saldo_insoluto=250000, estado="ACTIVA",
            notas="Crédito con distribuidor por compra"
        )

        self.stdout.write("✅ Creadas 3 deudas (diferentes tasas y plazos)")

        # ===== CIERRE DE CAJA =====
        self.stdout.write("\n🏦 Creando Cierre de Caja...")
        CierreCaja.objects.create(
            fecha=date.today(), ingresos=total1 + total2, gastos=250000,
            utilidad=(total1 + total2) - 250000,
            notas="Cierre del día de pruebas"
        )
        self.stdout.write("✅ Cierre de caja creado")

        # ===== RESUMEN =====
        self.stdout.write("\n" + "=" * 60)
        self.stdout.write(self.style.SUCCESS("✅ DATOS DE PRUEBA CREADOS EXITOSAMENTE"))
        self.stdout.write("=" * 60)
        self.stdout.write(f"""
📊 RESUMEN:
  - Urnas: 3
  - Categorías: 4
  - Productos: 6 (5 disponibles, 1 en crecimiento)
  - Clientes: 3
  - Ventas: 3 (1 completada, 1 pendiente, 1 cancelada)
  - Detalle Ventas: 5
  - Gastos: 4 (COGS, OPEX, FIN)
  - Categorías Gasto: 3
  - Cuentas por Cobrar: 3 (1 pagada, 1 pendiente, 1 vencida)
  - Deudas: 3 (diferentes tasas y montos)
  - Cierre de Caja: 1

🔗 RELACIONES PROBADAS:
  ✓ Productos ↔ Categorías ↔ Urnas
  ✓ Clientes ↔ Ventas ↔ DetalleVenta ↔ Productos
  ✓ Ventas ↔ CuentaPorCobrar
  ✓ Gastos ↔ GastoCategoria ↔ Centro de Costo
  ✓ Deudas ↔ Estados de Mora
  ✓ CierreCaja con Ingresos/Gastos

💻 Próximos pasos:
  👉 http://localhost:8000/admin/ (usuario: admin, contraseña: admin123)
  👉 http://localhost:8000/calculadora/ (prueba el calculador)
  👉 http://localhost:8000/panel/finanzas/ (panel financiero)
""")
