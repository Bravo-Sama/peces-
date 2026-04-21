from django.contrib import admin
from .models import Categoria, Producto, Urna, Venta, DetalleVenta, Gasto, GastoCategoria, CierreCaja, Cliente, CuentaPorCobrar, Deuda

# === MODELOS SIMPLES ===
admin.site.register(Categoria)
admin.site.register(Urna)

# === CLIENTE ===
@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'rut', 'email', 'creado')
    list_filter = ('creado',)
    search_fields = ('nombre', 'rut', 'email', 'telefonos')
    readonly_fields = ('creado',)
    fieldsets = (
        ('Información Personal', {
            'fields': ('nombre', 'rut', 'email')
        }),
        ('Contacto', {
            'fields': ('telefonos', 'direccion')
        }),
        ('Historial', {
            'fields': ('notas', 'creado'),
            'classes': ('collapse',)
        }),
    )

# === VENTA ===
@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ('numero_boleta', 'cliente_display', 'fecha', 'total', 'estado')
    list_filter = ('estado', 'fecha')
    search_fields = ('numero_boleta', 'cliente__nombre', 'cliente__rut', 'cliente_nombre', 'cliente_telefono')
    date_hierarchy = 'fecha'
    readonly_fields = ('carrito', 'numero_boleta', 'fecha')
    fieldsets = (
        ('Boleta', {
            'fields': ('numero_boleta', 'fecha', 'estado')
        }),
        ('Cliente', {
            'fields': ('cliente', 'cliente_nombre', 'cliente_telefono', 'direccion_envio')
        }),
        ('Detalle de Venta', {
            'fields': ('carrito', 'total')
        }),
    )

# === DETALLES DE VENTA ===
@admin.register(DetalleVenta)
class DetalleVentaAdmin(admin.ModelAdmin):
    list_display = ('venta', 'producto', 'cantidad', 'precio_historico')
    list_filter = ('venta__fecha',)
    search_fields = ('venta__numero_boleta', 'producto__nombre')
    readonly_fields = ('venta',)

# === GASTOS ===
@admin.register(GastoCategoria)
class GastoCategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)

@admin.register(Gasto)
class GastoAdmin(admin.ModelAdmin):
    list_display = ('descripcion', 'categoria', 'centro_costo', 'monto', 'fecha_vencimiento', 'pagado')
    list_filter = ('categoria', 'centro_costo', 'pagado', 'frecuencia', 'fecha')
    search_fields = ('descripcion', 'proveedor', 'tipo', 'cuenta')
    date_hierarchy = 'fecha'
    readonly_fields = ('fecha', 'creado') if hasattr(Gasto, 'creado') else ('fecha',)
    fieldsets = (
        ('Clasificación', {
            'fields': ('categoria', 'centro_costo', 'tipo', 'fecha')
        }),
        ('Detalles', {
            'fields': ('proveedor', 'descripcion', 'monto', 'frecuencia', 'cuenta')
        }),
        ('Vencimiento y Pago', {
            'fields': ('fecha_vencimiento', 'pagado', 'fecha_pago')
        }),
        ('Notas', {
            'fields': ('notas',),
            'classes': ('collapse',)
        }),
    )

# === CUENTAS POR COBRAR ===
@admin.register(CuentaPorCobrar)
class CuentaPorCobrarAdmin(admin.ModelAdmin):
    list_display = ('factura_numero', 'cliente', 'fecha_emision', 'monto', 'saldo_restante', 'estado_display')
    list_filter = ('pagado', 'fecha_emision')
    search_fields = ('factura_numero', 'cliente__nombre', 'cliente__rut', 'descripcion')
    date_hierarchy = 'fecha_emision'
    readonly_fields = ('creado', 'estado_display')

# === DEUDAS ===
@admin.register(Deuda)
class DeudaAdmin(admin.ModelAdmin):
    list_display = ('institucion', 'saldo_insoluto', 'tasa_interes_anual', 'cuota_mensual', 'estado')
    list_filter = ('estado', 'fecha_inicio')
    search_fields = ('institucion',)
    ordering = ('-saldo_insoluto',)
    readonly_fields = ('creado',)

# === CIERRES DE CAJA ===
@admin.register(CierreCaja)
class CierreCajaAdmin(admin.ModelAdmin):
    list_display = ('fecha', 'ingresos', 'gastos', 'utilidad')
    date_hierarchy = 'fecha'
    ordering = ('-fecha',)
    readonly_fields = ('fecha', 'creado')

# === PRODUCTOS ===
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'precio', 'stock', 'estado', 'tipo')
    list_filter = ('categoria', 'estado', 'naturaleza', 'tipo_agua')
    search_fields = ('nombre', 'descripcion')
    ordering = ('-id',)
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'categoria', 'descripcion', 'imagen', 'precio', 'stock')
        }),
        ('Estado', {
            'fields': ('estado', 'fecha_listo')
        }),
        ('Biología', {
            'fields': ('tipo', 'naturaleza', 'tipo_agua', 'ph_min', 'ph_max', 'temp_min', 'temp_max', 'litros_necesarios')
        }),
        ('Ubicación', {
            'fields': ('urna',),
            'classes': ('collapse',)
        }),
    )