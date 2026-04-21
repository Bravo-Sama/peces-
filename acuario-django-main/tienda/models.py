from django.db import models
from django.utils import timezone

"""
Modelos principales de la tienda.
- Categoria / Urna: organización del inventario y ubicación de productos.
- Producto: catálogo, precios y estado de cada ítem.
- Cliente / Venta / DetalleVenta: pedidos y boletas generadas desde el front-end.
- Gasto / CuentaPorCobrar / Deuda / CierreCaja: gestión financiera y flujo de caja.
"""

# ==========================================
# 1. MODELOS DE CLASIFICACIÓN Y UBICACIÓN
# ==========================================
class Categoria(models.Model):
    nombre = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre

class Urna(models.Model):
    nombre = models.CharField(max_length=50, help_text="Ej: Urna 1 - Exhibición, Urna 2 - Cuarentena")
    litros = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.nombre} ({self.litros}L)"

# ==========================================
# 2. MODELO PRINCIPAL DE INVENTARIO
# ==========================================
class Producto(models.Model):
    NATURALEZA_CHOICES = [
        ('PACIFICA', 'Pacífica'),
        ('AGRESIVA', 'Agresiva / Territorial'),
        ('NA', 'No Aplica (Planta/Sustrato)'),
    ]
    TIPO_AGUA_CHOICES = [
        ('DULCE', 'Agua Dulce Tropical'),
        ('FRIA', 'Agua Fría'),
        ('SALADA', 'Agua Salada'),
        ('NA', 'No Aplica'),
    ]
    ESPECIE_CHOICES = [
        ('PEZ', 'Pez'),
        ('INVERT', 'Invertebrado (Caracol/Gamba)'),
        ('PLANT', 'Planta'),
        ('ACC', 'Accesorio/Sustrato'),
    ]
    
    # NUEVO: Estados del producto
    ESTADO_CHOICES = [
        ('DISPONIBLE', 'Disponible para Venta'),
        ('CRECIMIENTO', 'En Crecimiento (Visible como Próximamente)'),
        ('CUARENTENA', 'En Cuarentena (Oculto al cliente)'),
    ]

    # --- CAMPOS VISUALES Y DE VENTA ---
    nombre = models.CharField(max_length=100)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)
    urna = models.ForeignKey(Urna, on_delete=models.SET_NULL, null=True, blank=True, help_text="¿En qué pecera física se encuentra?")
    
    descripcion = models.TextField(verbose_name="Descripción detallada")
    precio = models.IntegerField(help_text="Precio en CLP")
    stock = models.IntegerField(default=0, help_text="Cantidad física actual")
    
    # Control de Estados (Crecimiento / Cuarentena)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='DISPONIBLE')
    fecha_listo = models.DateField(null=True, blank=True, help_text="Fecha estimada en que termina el crecimiento o cuarentena")
    
    imagen = models.ImageField(upload_to='productos/', null=True, blank=True)
    
    # --- CAMPOS BIOLÓGICOS ---
    naturaleza = models.CharField(max_length=20, choices=NATURALEZA_CHOICES, default='NA')
    tipo = models.CharField(max_length=10, choices=ESPECIE_CHOICES, default='ACC')
    tipo_agua = models.CharField(max_length=10, choices=TIPO_AGUA_CHOICES, default='NA')
    ph_min = models.DecimalField(max_digits=3, decimal_places=1, default=7.0)
    ph_max = models.DecimalField(max_digits=3, decimal_places=1, default=7.5)
    temp_min = models.IntegerField(default=24)
    temp_max = models.IntegerField(default=28)
    litros_necesarios = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.nombre} - Stock: {self.stock} ({self.estado})"

# ==========================================
# 3. MODELOS DE VENTAS (PEDIDOS) Y GASTOS
# ==========================================
class Cliente(models.Model):
    nombre = models.CharField(max_length=120)
    rut = models.CharField(max_length=30, blank=True, null=True, help_text="RUT del cliente")
    telefonos = models.JSONField(blank=True, default=list, help_text="Listado de teléfonos de contacto")
    email = models.EmailField(blank=True)
    direccion = models.CharField(max_length=255, blank=True, help_text="Dirección principal del cliente")
    notas = models.TextField(blank=True, help_text="Notas adicionales del cliente")
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['nombre']

    # El cliente almacena datos de contacto que pueden vincularse a una venta.

    def __str__(self):
        if self.rut:
            return f"{self.nombre} ({self.rut})"
        return self.nombre

    def telefonos_display(self):
        return ', '.join(self.telefonos) if self.telefonos else '-'


class Venta(models.Model):
    # El modelo Venta representa una orden del catálogo.
    # Se guarda el carrito en JSON para preservar el snapshot de la compra,
    # y también se usan DetalleVenta para facilitar los informes y la relación con productos.
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pedido Pendiente (Por revisar)'),
        ('COMPLETADA', 'Venta Completada y Pagada'),
        ('CANCELADA', 'Cancelada (Stock devuelto)'),
    ]
    
    fecha = models.DateTimeField(auto_now_add=True)
    numero_boleta = models.PositiveIntegerField(unique=True, null=True, blank=True, help_text="Número de boleta asignado a la compra")
    cliente = models.ForeignKey(Cliente, on_delete=models.SET_NULL, null=True, blank=True)
    cliente_nombre = models.CharField(max_length=100, blank=True, help_text="Nombre de quien hace el pedido")
    cliente_telefono = models.CharField(max_length=20, blank=True, help_text="Teléfono de contacto")
    direccion_envio = models.CharField(max_length=255, blank=True, help_text="Dirección de envío")
    carrito = models.JSONField(blank=True, null=True, default=list, help_text="Carrito guardado al momento de la venta")
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='PENDIENTE')
    total = models.IntegerField(default=0, help_text="Total a pagar en CLP")

    class Meta:
        ordering = ['-fecha']

    def __str__(self):
        boleta_text = f"Boleta #{self.numero_boleta}" if self.numero_boleta else f"Pedido #{self.id}"
        cliente_text = self.cliente_display
        return f"{boleta_text} - {cliente_text} - ${self.total} ({self.estado})"

    def save(self, *args, **kwargs):
        # Asigna automáticamente un número de boleta correlativo si aún no existe.
        if self.numero_boleta is None:
            ultimo = Venta.objects.aggregate(models.Max('numero_boleta'))['numero_boleta__max'] or 0
            self.numero_boleta = ultimo + 1
        
        # Lógica de manejo de stock
        if self.pk:
            old_venta = Venta.objects.get(pk=self.pk)
            # Si pasa a COMPLETADA, descontar stock
            if old_venta.estado != 'COMPLETADA' and self.estado == 'COMPLETADA':
                for detalle in self.detalles.all():
                    if detalle.producto:
                        detalle.producto.stock -= detalle.cantidad
                        detalle.producto.save()
            # Si pasa de COMPLETADA a CANCELADA, devolver stock
            elif old_venta.estado == 'COMPLETADA' and self.estado == 'CANCELADA':
                for detalle in self.detalles.all():
                    if detalle.producto:
                        detalle.producto.stock += detalle.cantidad
                        detalle.producto.save()

        super().save(*args, **kwargs)

    @property
    def cliente_display(self):
        if self.cliente:
            return str(self.cliente)
        return self.cliente_nombre or 'Cliente pendiente'


class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.SET_NULL, null=True)
    cantidad = models.IntegerField(default=1)
    precio_historico = models.IntegerField(help_text="Precio unitario al momento del pedido")

    def __str__(self):
        nombre_prod = self.producto.nombre if self.producto else "Producto Eliminado"
        return f"{self.cantidad}x {nombre_prod} (Pedido #{self.venta.id})"

# GastoCategoria es una etiqueta simple para clasificar gastos.
class GastoCategoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name = 'Categoría de gasto'
        verbose_name_plural = 'Categorías de gasto'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Gasto(models.Model):
    # Gasto representa una obligación de pago o costo del negocio.
    # Usa centro_costo para separar COGS, OPEX, financiero y otros.
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('PAGADO', 'Pagado'),
        ('VENCIDO', 'Vencido'),
    ]

    CENTRO_COSTO_CHOICES = [
        ('COGS', 'Costo de Ventas (COGS)'),
        ('OPEX', 'Gastos Operativos (OPEX)'),
        ('FIN', 'Financiero / Deuda'),
        ('OTRO', 'Otro'),
    ]

    FRECUENCIA_CHOICES = [
        ('UNICO', 'Único'),
        ('MENSUAL', 'Mensual'),
        ('TRIMESTRAL', 'Trimestral'),
        ('ANUAL', 'Anual'),
    ]

    fecha = models.DateField(default=timezone.now)
    categoria = models.ForeignKey(GastoCategoria, on_delete=models.SET_NULL, null=True, blank=True)
    centro_costo = models.CharField(max_length=10, choices=CENTRO_COSTO_CHOICES, default='OPEX', help_text='Centro de costo para este gasto')
    tipo = models.CharField(max_length=100, blank=True, help_text="Escribe un tipo de gasto si no usas categoría")
    proveedor = models.CharField(max_length=100, blank=True, help_text="Proveedor o cuenta responsable")
    descripcion = models.CharField(max_length=255)
    monto = models.IntegerField(help_text="Monto en CLP")
    fecha_vencimiento = models.DateField(null=True, blank=True)
    pagado = models.BooleanField(default=False)
    fecha_pago = models.DateField(null=True, blank=True)
    frecuencia = models.CharField(max_length=15, choices=FRECUENCIA_CHOICES, default='UNICO')
    cuenta = models.CharField(max_length=100, blank=True, help_text="Cuenta bancaria, tarjeta o sistema de pago")
    notas = models.TextField(blank=True, help_text="Notas adicionales o factura asociada")

    class Meta:
        ordering = ['-fecha_vencimiento', '-fecha']

    def __str__(self):
        categoria_text = self.categoria.nombre if self.categoria else self.tipo or 'Gasto general'
        return f"{categoria_text} - ${self.monto}"

    @property
    def tipo_display(self):
        return self.categoria.nombre if self.categoria else self.tipo or 'Gasto general'

    @property
    def estado(self):
        if self.pagado:
            return 'PAGADO'
        if self.fecha_vencimiento and self.fecha_vencimiento < timezone.now().date():
            return 'VENCIDO'
        return 'PENDIENTE'

    def estado_display(self):
        if self.pagado:
            return 'Pagado'
        if self.fecha_vencimiento and self.fecha_vencimiento < timezone.now().date():
            return 'Vencido'
        return 'Pendiente'


# CuentaPorCobrar es el registro de lo que un cliente debe pagar.
# Se usa para poder distinguir facturas pendientes y vencidas del flujo de caja.
class CuentaPorCobrar(models.Model):
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('PAGADO', 'Pagado'),
        ('ATRASADO', 'Atrasado'),
    ]

    venta = models.ForeignKey(Venta, on_delete=models.SET_NULL, null=True, blank=True, related_name='cuentas_por_cobrar')
    cliente = models.ForeignKey(Cliente, on_delete=models.SET_NULL, null=True, blank=True)
    factura_numero = models.CharField(max_length=50, blank=True, help_text='Número de factura o boleta asociada')
    fecha_emision = models.DateField(default=timezone.now)
    fecha_vencimiento = models.DateField(null=True, blank=True)
    monto = models.IntegerField(help_text='Monto total a cobrar en CLP')
    saldo_restante = models.IntegerField(default=0, help_text='Saldo pendiente de cobro')
    pagado = models.BooleanField(default=False)
    fecha_pago = models.DateField(null=True, blank=True)
    descripcion = models.CharField(max_length=255, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Cuenta por cobrar'
        verbose_name_plural = 'Cuentas por cobrar'
        ordering = ['-fecha_vencimiento', '-fecha_emision']

    def __str__(self):
        cliente_text = self.cliente.nombre if self.cliente else self.factura_numero or 'Cliente pendiente'
        return f"CxC {self.factura_numero or self.id} - {cliente_text} - ${self.saldo_restante}"

    @property
    def estado(self):
        if self.pagado or self.saldo_restante <= 0:
            return 'PAGADO'
        if self.fecha_vencimiento and self.fecha_vencimiento < timezone.now().date():
            return 'ATRASADO'
        return 'PENDIENTE'

    @property
    def estado_display(self):
        if self.pagado or self.saldo_restante <= 0:
            return 'Pagado'
        if self.fecha_vencimiento and self.fecha_vencimiento < timezone.now().date():
            return 'Atrasado'
        return 'Pendiente'

    @property
    def dias_mora(self):
        if self.fecha_vencimiento and self.fecha_vencimiento < timezone.now().date() and not self.pagado:
            return (timezone.now().date() - self.fecha_vencimiento).days
        return 0


# Deuda registra pasivos financieros y permite priorizar pagos por tasa.
class Deuda(models.Model):
    ESTADO_CHOICES = [
        ('ACTIVA', 'Activa'),
        ('EN_MORA', 'En mora'),
        ('CERRADA', 'Cerrada'),
    ]

    institucion = models.CharField(max_length=120)
    monto_inicial = models.IntegerField(help_text='Monto original del crédito en CLP')
    tasa_interes_anual = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text='Tasa anual en %')
    cuota_mensual = models.IntegerField(help_text='Cuota mensual estimada en CLP')
    plazo_meses = models.IntegerField(help_text='Plazo restante en meses')
    saldo_insoluto = models.IntegerField(help_text='Saldo pendiente en CLP')
    fecha_inicio = models.DateField(default=timezone.now)
    fecha_ultimo_pago = models.DateField(null=True, blank=True)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='ACTIVA')
    notas = models.TextField(blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Deuda'
        verbose_name_plural = 'Deudas'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f"{self.institucion} - ${self.saldo_insoluto} ({self.get_estado_display()})"

    @property
    def porcentaje_interes(self):
        # Utilidad de conveniencia para cálculos y presentación.
        return float(self.tasa_interes_anual)


# CierreCaja recoge cifras diarias para comparar ingresos, gastos y utilidad.
class CierreCaja(models.Model):
    fecha = models.DateField(auto_now_add=True)  # Cuando se registra el cierre
    fecha_inicio = models.DateField(null=True, blank=True, help_text='Inicio del rango de cierre')
    fecha_fin = models.DateField(null=True, blank=True, help_text='Fin del rango de cierre')
    ingresos = models.IntegerField(default=0, help_text='Total de ventas completadas')
    gastos = models.IntegerField(default=0, help_text='Total de gastos registrados')
    utilidad = models.IntegerField(default=0, help_text='Ingresos menos gastos')
    notas = models.TextField(blank=True, help_text='Notas sobre el cierre (detalles, observaciones)')
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Cierre de caja'
        verbose_name_plural = 'Cierres de caja'
        ordering = ['-fecha']

    def __str__(self):
        if self.fecha_inicio and self.fecha_fin:
            return f"Cierre {self.fecha_inicio} a {self.fecha_fin} - ${self.utilidad}"
        return f"Cierre {self.fecha} - ${self.utilidad}"
