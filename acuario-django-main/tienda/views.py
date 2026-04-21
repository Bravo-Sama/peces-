from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, Sum, F, Case, When, IntegerField
from django.views.decorators.http import require_POST
from .models import Producto, Categoria, Gasto, GastoCategoria, CierreCaja, Venta, DetalleVenta, CuentaPorCobrar, Deuda, Cliente
from .forms import ProductoForm, CategoriaForm, GastoForm, CuentaPorCobrarForm, DeudaForm
from django.core.paginator import Paginator
from datetime import date, timedelta, datetime
import json
from django.http import HttpResponse

# --- VISTA 1: CATÁLOGO ---
def catalogo(request):
    productos = Producto.objects.all()
    categorias = Categoria.objects.all()
    categoria_id = request.GET.get('categoria')
    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)
    busqueda = request.GET.get('q')
    if busqueda:
        productos = productos.filter(Q(nombre__icontains=busqueda) | Q(descripcion__icontains=busqueda))
    producto_ids = list(Producto.objects.values_list('id', flat=True))
    context = {
        'productos': productos,
        'categorias': categorias,
        'filtro_actual': int(categoria_id) if categoria_id else None,
        'busqueda_actual': busqueda,
        'producto_ids': producto_ids,
    }
    return render(request, 'tienda/catalogo.html', context)

# --- VISTA 2: CALCULADORA ---
def calculadora_acuario(request):
    mi_acuario = request.session.get('mi_acuario', {
        'largo': 0, 'ancho': 0, 'alto': 0, 'litros': 0, 'peces': []
    })

    if request.method == 'POST' and 'calcular_litros' in request.POST:
        try:
            largo = int(request.POST.get('largo', 0))
            ancho = int(request.POST.get('ancho', 0))
            alto = int(request.POST.get('alto', 0))
            litros = (largo * ancho * alto) / 1000
            mi_acuario.update({'largo': largo, 'ancho': ancho, 'alto': alto, 'litros': round(litros, 1)})
            request.session['mi_acuario'] = mi_acuario
        except ValueError: pass

    if request.method == 'POST' and 'agregar_pez' in request.POST:
        pez_id = request.POST.get('pez_id')
        cantidad = int(request.POST.get('cantidad', 1))
        if pez_id:
            for _ in range(cantidad):
                mi_acuario['peces'].append(int(pez_id))
            request.session['mi_acuario'] = mi_acuario
    
    if request.method == 'POST' and 'eliminar_pez' in request.POST:
        pez_id_eliminar = int(request.POST.get('eliminar_pez'))
        cantidad_a_borrar = int(request.POST.get('cantidad_eliminar', 1)) 
        cantidad_actual = mi_acuario['peces'].count(pez_id_eliminar)
        borrar_real = min(cantidad_a_borrar, cantidad_actual)

        for _ in range(borrar_real):
            mi_acuario['peces'].remove(pez_id_eliminar)
            
        request.session['mi_acuario'] = mi_acuario
        return redirect('/calculadora/#resultados')

    if request.GET.get('limpiar'):
        request.session['mi_acuario'] = {'largo': 0, 'ancho': 0, 'alto': 0, 'litros': 0, 'peces': []}
        return redirect('calculadora')

    peces_en_tanque_qs = Producto.objects.filter(id__in=mi_acuario['peces'])
    peces_visual = []
    ids_lista = mi_acuario['peces']
    for pez in peces_en_tanque_qs:
        qty = ids_lista.count(pez.id)
        peces_visual.append({'obj': pez, 'cantidad': qty})

    alertas = []
    info = {'litros_ocupados': 0, 'temp_ideal': 'N/A'}

    if peces_en_tanque_qs.exists():
        t_min = max(p.temp_min for p in peces_en_tanque_qs)
        t_max = min(p.temp_max for p in peces_en_tanque_qs)
        if t_min > t_max:
            alertas.append("⚠️ **Temperatura:** Tienes peces de agua fría mezclados con tropicales.")
        else:
            info['temp_ideal'] = f"{t_min}°C - {t_max}°C"

        agresivos = peces_en_tanque_qs.filter(naturaleza='AGRESIVA')
        pacificos = peces_en_tanque_qs.filter(naturaleza='PACIFICA')

        if agresivos.exists() and pacificos.exists():
            names = ", ".join({p.nombre for p in agresivos})
            alertas.append(f"☠️ **Peligro:** Peces agresivos ({names}) atacarán a los pacíficos.")
        
        if agresivos.exists():
            count_agresivos = 0
            for pid in ids_lista:
                if agresivos.filter(id=pid).exists(): count_agresivos += 1
            
            if count_agresivos > 1:
                l_max = max(p.litros_necesarios for p in agresivos)
                l_min = min(p.litros_necesarios for p in agresivos)
                if l_max >= (l_min * 3):
                    alertas.append("⚠️ **Depredación:** Tienes peces agresivos de tamaños muy distintos. El grande comerá al chico.")
                
                bettas_en_tanque = 0
                for pid in ids_lista:
                    p = agresivos.filter(id=pid).first()
                    if p and 'Betta' in p.nombre: bettas_en_tanque += 1
                
                if bettas_en_tanque > 1:
                    alertas.append("⚔️ **Pelea Mortal:** No juntes dos o más Bettas Macho. Se matarán.")

        total_l = sum(Producto.objects.get(id=pid).litros_necesarios for pid in ids_lista)
        info['litros_ocupados'] = total_l
        if mi_acuario['litros'] > 0 and total_l > mi_acuario['litros']:
            alertas.append(f"🐟 **Sobrepoblación:** Necesitas {total_l}L, tienes {mi_acuario['litros']}L.")

    # CORRECCIÓN AQUÍ: Cambiamos disponible=True por estado='DISPONIBLE'
    catalogo_sel = Producto.objects.filter(Q(tipo='PEZ') | Q(tipo='INVERT'), estado='DISPONIBLE')

    return render(request, 'tienda/calculadora.html', {
        'acuario': mi_acuario,
        'peces_visual': peces_visual, 
        'catalogo': catalogo_sel,
        'alertas': alertas,
        'info': info
    })

@require_POST
def guardar_pedido(request):
    carrito_raw = request.POST.get('carrito_data', '').strip()
    pedido_total_str = request.POST.get('pedido_total', '0').strip().replace('.', '').replace(',', '')

    print(f"[GUARDAR_PEDIDO] Datos recibidos: carrito_raw={carrito_raw[:50] if carrito_raw else 'vacío'}..., total={pedido_total_str}")

    if not carrito_raw:
        print("[GUARDAR_PEDIDO] ❌ Carrito vacío, redirigiendo a catalogo")
        return redirect('catalogo')

    try:
        carrito = json.loads(carrito_raw)
        print(f"[GUARDAR_PEDIDO] ✓ JSON parseado: {len(carrito)} items")
    except json.JSONDecodeError as e:
        print(f"[GUARDAR_PEDIDO] ❌ Error parseando JSON: {e}")
        return redirect('catalogo')

    if not isinstance(carrito, list) or len(carrito) == 0:
        print(f"[GUARDAR_PEDIDO] ❌ Carrito no es lista válida o está vacío")
        return redirect('catalogo')

    try:
        total = int(pedido_total_str) if pedido_total_str else 0
        print(f"[GUARDAR_PEDIDO] ✓ Total obtenido del formulario: {total}")
    except ValueError:
        # Calcular total desde items si no lo proporciona el cliente
        total = sum(
            max(0, int(float(item.get('precio', 0)))) * max(1, int(item.get('cantidad', 1)))
            for item in carrito
        )
        print(f"[GUARDAR_PEDIDO] ℹ️ Total calculado desde items: {total}")

    # Validación de stock en servidor antes de crear la venta
    insuficiente = []
    productos_cache = {}
    for item in carrito:
        try:
            producto_id = int(item.get('id', 0))
            cantidad_solicitada = max(1, int(item.get('cantidad', 1)))
        except Exception:
            cantidad_solicitada = 1
            producto_id = 0

        if producto_id in productos_cache:
            producto = productos_cache[producto_id]
        else:
            producto = Producto.objects.filter(id=producto_id).first()
            productos_cache[producto_id] = producto

        if not producto:
            insuficiente.append((producto_id, 'no encontrado'))
            continue

        if producto.stock < cantidad_solicitada:
            insuficiente.append((producto.nombre, f'stock insuficiente (queda {producto.stock})'))

    if insuficiente:
        print(f"[GUARDAR_PEDIDO] ❌ Stock insuficiente o productos faltantes: {insuficiente}")
        return redirect('catalogo')

    # Crear venta en PENDIENTE y luego crear detalles; finalmente marcar COMPLETADA para activar la lógica de stock en save()
    try:
        venta = Venta.objects.create(
            cliente=None,
            cliente_nombre='',
            cliente_telefono='',
            direccion_envio='',
            carrito=carrito,
            total=total,
            estado='PENDIENTE',
        )
        print(f"[GUARDAR_PEDIDO] ✓ Venta creada (PENDIENTE): id={venta.id}, total={total}")
    except Exception as e:
        print(f"[GUARDAR_PEDIDO] ❌ Error creando Venta: {e}")
        return redirect('catalogo')

    # Crear DetalleVenta para cada item
    items_creados = 0
    try:
        for item in carrito:
            producto_id = int(item.get('id', 0))
            producto = productos_cache.get(producto_id) or Producto.objects.filter(id=producto_id).first()
            if not producto:
                continue

            cantidad_item = max(1, int(item.get('cantidad', 1)))
            precio_item = max(0, int(float(item.get('precio', 0))))

            DetalleVenta.objects.create(
                venta=venta,
                producto=producto,
                cantidad=cantidad_item,
                precio_historico=precio_item,
            )
            items_creados += 1
            print(f"[GUARDAR_PEDIDO]   ✓ DetalleVenta #{items_creados}: {producto.id} x{cantidad_item}")
    except Exception as e:
        print(f"[GUARDAR_PEDIDO] ❌ Error creando detalles: {e}")
        # Intentar limpiar la venta creada
        try:
            venta.delete()
        except Exception:
            pass
        return redirect('catalogo')

    # Marcar venta como COMPLETADA para que la lógica de stock en Venta.save() se ejecute
    try:
        venta.estado = 'COMPLETADA'
        venta.save()
        print(f"[GUARDAR_PEDIDO] ✓ Venta marcada como COMPLETADA y stock ajustado (si aplica): id={venta.id}")
    except Exception as e:
        print(f"[GUARDAR_PEDIDO] ❌ Error al completar la venta: {e}")
        try:
            venta.delete()
        except Exception:
            pass
        return redirect('catalogo')

    print(f"[GUARDAR_PEDIDO] ✓ Proceso completado: {items_creados} detalles creados")
    print(f"[GUARDAR_PEDIDO] → Redirigiendo a confirmacion_pedido/{venta.id}")

    return redirect('confirmacion_pedido', pk=venta.id)

# --- VISTA DE CONFIRMACIÓN DE PEDIDO ---
def confirmacion_pedido(request, pk):
    print(f"[CONFIRMACION_PEDIDO] Mostrando confirmación para pk={pk}")
    
    venta = get_object_or_404(Venta, pk=pk)
    detalles = venta.detalles.all()
    
    print(f"[CONFIRMACION_PEDIDO] ✓ Venta #{venta.numero_boleta}: ${venta.total}, {detalles.count()} detalles")
    
    context = {
        'venta': venta,
        'detalles': detalles,
        'numero_boleta': venta.numero_boleta,
        'total': venta.total,
    }
    return render(request, 'tienda/confirmacion_pedido.html', context)

# --- VISTAS DE ADMINISTRADOR ---
@staff_member_required(login_url='/login/')
def panel_admin(request):
    query = request.GET.get('q', '')
    if query:
        lista_productos = Producto.objects.filter(nombre__icontains=query).order_by('-id')
    else:
        lista_productos = Producto.objects.all().order_by('-id')

    paginator = Paginator(lista_productos, 10) 
    page_number = request.GET.get('page')
    productos_paginados = paginator.get_page(page_number)

    total_productos = Producto.objects.count()
    # CORRECCIÓN AQUÍ: Contamos los que tienen estado DISPONIBLE
    activos = Producto.objects.filter(estado='DISPONIBLE').count()
    agotados = Producto.objects.filter(stock=0).count()
    bajo_stock = Producto.objects.filter(stock__gt=0, stock__lte=5) # Umbral de 5 unidades

    # NUEVA LÓGICA: Buscar peces en cuarentena/crecimiento que ya cumplieron la fecha
    alertas_medicas = Producto.objects.filter(
        estado__in=['CUARENTENA', 'CRECIMIENTO'],
        fecha_listo__lte=date.today() # lte = Less Than or Equal (Menor o igual a hoy)
    )

    context = {
        'productos': productos_paginados, 
        'total_productos': total_productos,
        'activos': activos,
        'agotados': agotados,
        'bajo_stock_count': bajo_stock.count(),
        'bajo_stock_items': bajo_stock,
        'query': query,
        'alertas_medicas': alertas_medicas # Enviamos las alertas al HTML
    }
    return render(request, 'tienda/panel_admin.html', context)

@staff_member_required(login_url='/login/')
def panel_finanzas(request):
    """
    Panel de finanzas optimizado con agregaciones SQL.
    Evita N+1 queries usando Sum(), Count() y filter() eficientemente.
    """
    categoria_id = request.GET.get('categoria', '')
    tipo = request.GET.get('tipo', '')
    estado = request.GET.get('estado', '')
    
    # Filtros base para gastos
    gastos = Gasto.objects.all()
    if categoria_id:
        gastos = gastos.filter(categoria_id=categoria_id)
    if tipo:
        gastos = gastos.filter(tipo__icontains=tipo)
    
    if estado == 'PAGADO':
        gastos = gastos.filter(pagado=True)
    elif estado == 'PENDIENTE':
        gastos = gastos.filter(pagado=False, fecha_vencimiento__gte=date.today())
    elif estado == 'VENCIDO':
        gastos = gastos.filter(pagado=False, fecha_vencimiento__lt=date.today())
    
    # === AGREGACIONES DE GASTOS (una sola query por categoría) ===
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)
    next_week = today + timedelta(days=7)
    
    # Totales generales
    total_registrado = Gasto.objects.aggregate(Sum('monto'))['monto__sum'] or 0
    total_pagado = Gasto.objects.filter(pagado=True).aggregate(Sum('monto'))['monto__sum'] or 0
    total_pendiente = Gasto.objects.filter(pagado=False, fecha_vencimiento__gte=today).aggregate(Sum('monto'))['monto__sum'] or 0
    total_vencido = Gasto.objects.filter(pagado=False, fecha_vencimiento__lt=today).aggregate(Sum('monto'))['monto__sum'] or 0
    
    # Totales por período
    total_dia = Gasto.objects.filter(fecha=today).aggregate(Sum('monto'))['monto__sum'] or 0
    total_semana = Gasto.objects.filter(fecha__gte=week_start, fecha__lte=today).aggregate(Sum('monto'))['monto__sum'] or 0
    total_mes = Gasto.objects.filter(fecha__gte=month_start, fecha__lte=today).aggregate(Sum('monto'))['monto__sum'] or 0
    
    gastos_cxp_proxima_semana = Gasto.objects.filter(pagado=False, fecha_vencimiento__gte=today, fecha_vencimiento__lte=next_week)
    total_cxp_7dias = gastos_cxp_proxima_semana.aggregate(Sum('monto'))['monto__sum'] or 0
    count_cxp_7dias = gastos_cxp_proxima_semana.count()
    
    # === AGREGACIONES DE CUENTAS POR COBRAR ===
    cuentas_por_cobrar = CuentaPorCobrar.objects.all()
    
    cxc_proxima_semana_qs = cuentas_por_cobrar.filter(pagado=False, fecha_vencimiento__gte=today, fecha_vencimiento__lte=next_week)
    total_cxc_7dias = cxc_proxima_semana_qs.aggregate(Sum('saldo_restante'))['saldo_restante__sum'] or 0
    count_cxc_7dias = cxc_proxima_semana_qs.count()
    
    total_cxc = cuentas_por_cobrar.aggregate(Sum('monto'))['monto__sum'] or 0
    total_cxc_pendiente = cuentas_por_cobrar.filter(pagado=False).aggregate(Sum('saldo_restante'))['saldo_restante__sum'] or 0
    total_cxc_vencido = cuentas_por_cobrar.filter(pagado=False, fecha_vencimiento__lt=today).aggregate(Sum('saldo_restante'))['saldo_restante__sum'] or 0
    total_cxc_pagado = cuentas_por_cobrar.filter(pagado=True).aggregate(Sum('monto'))['monto__sum'] or 0
    
    # Días promedio de cobro
    cxc_pagadas = cuentas_por_cobrar.filter(pagado=True, fecha_pago__isnull=False)
    dpc_values = [
        (c.fecha_pago - c.fecha_emision).days
        for c in cxc_pagadas
        if c.fecha_pago and c.fecha_emision
    ]
    dias_promedio_cobro = int(sum(dpc_values) / len(dpc_values)) if dpc_values else 0
    
    # === AGREGACIONES DE DEUDAS ===
    deudas = Deuda.objects.all()
    total_deuda = deudas.aggregate(Sum('saldo_insoluto'))['saldo_insoluto__sum'] or 0
    deuda_mayor_tasa = deudas.order_by('-tasa_interes_anual').first()
    
    # === GASTOS POR CENTRO DE COSTO (una sola query) ===
    gastos_por_centro_raw = Gasto.objects.values('centro_costo').annotate(total=Sum('monto'))
    gastos_por_centro = {item['centro_costo']: item['total'] for item in gastos_por_centro_raw}
    
    # Asegurar que todas las claves existan
    for centro, label in Gasto.CENTRO_COSTO_CHOICES:
        gastos_por_centro.setdefault(centro, 0)
    
    # Preparar datos para Chart.js (Gastos por Centro de Costo)
    chart_labels = [label for centro, label in Gasto.CENTRO_COSTO_CHOICES]
    chart_data = [int(gastos_por_centro.get(centro, 0)) for centro, label in Gasto.CENTRO_COSTO_CHOICES]
    
    # Datos de ventas para comparación (últimos 30 días)
    ventas_30d = Venta.objects.filter(
        fecha__gte=today - timedelta(days=30),
        estado='COMPLETADA'
    ).aggregate(Sum('total'))['total__sum'] or 0

    # === CIERRES Y CATEGORÍAS ===
    cierres = CierreCaja.objects.all()[:5]
    categorias = GastoCategoria.objects.all()

    context = {
        # ...existing code...
        'gastos_por_centro': gastos_por_centro,
        'chart_labels_json': json.dumps(chart_labels),
        'chart_data_json': json.dumps(chart_data),
        'ventas_30d': ventas_30d,
        'cierres': cierres,
        'today': today,
    }
    return render(request, 'tienda/panel_finanzas.html', context)


@staff_member_required(login_url='/login/')
def exportar_finanzas_excel(request):
    """
    Genera un archivo Excel con todos los datos financieros de la semana.
    Incluye: Resumen, Gastos, Cuentas por Cobrar, Deudas e Ingresos.
    """
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    
    # Crear libro de trabajo
    wb = Workbook()
    wb.remove(wb.active)  # Eliminar hoja por defecto
    
    # === HOJA 1: RESUMEN SEMANAL ===
    ws_resumen = wb.create_sheet("Resumen Semanal", 0)
    
    # Obtener datos
    total_ingresos_semana = Venta.objects.filter(
        fecha__gte=week_start, 
        fecha__lte=today,
        estado='COMPLETADA'
    ).aggregate(Sum('total'))['total__sum'] or 0
    
    total_gastos_semana = Gasto.objects.filter(
        fecha__gte=week_start,
        fecha__lte=today
    ).aggregate(Sum('monto'))['monto__sum'] or 0
    
    total_cxc_pendiente_semana = CuentaPorCobrar.objects.filter(
        fecha_emision__gte=week_start,
        fecha_emision__lte=today,
        pagado=False
    ).aggregate(Sum('saldo_restante'))['saldo_restante__sum'] or 0
    
    total_deuda_semana = Deuda.objects.filter(
        creado__date__gte=week_start,
        creado__date__lte=today
    ).aggregate(Sum('saldo_insoluto'))['saldo_insoluto__sum'] or 0
    
    utilidad_semana = total_ingresos_semana - total_gastos_semana
    
    # Estilos
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    title_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    title_font = Font(bold=True, color="FFFFFF", size=14)
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Encabezado
    ws_resumen['A1'] = f"RESUMEN FINANCIERO SEMANAL"
    ws_resumen['A1'].font = title_font
    ws_resumen['A1'].fill = title_fill
    ws_resumen.merge_cells('A1:B1')
    
    ws_resumen['A2'] = f"Semana del {week_start.strftime('%d/%m/%Y')} al {today.strftime('%d/%m/%Y')}"
    ws_resumen['A2'].font = Font(size=11, italic=True)
    
    # Datos
    row = 4
    ws_resumen['A' + str(row)] = "CONCEPTO"
    ws_resumen['B' + str(row)] = "MONTO ($)"
    for col in ['A', 'B']:
        ws_resumen[col + str(row)].fill = header_fill
        ws_resumen[col + str(row)].font = header_font
        ws_resumen[col + str(row)].border = border
    
    datos_resumen = [
        ("Total Ingresos (Ventas)", total_ingresos_semana),
        ("Total Gastos", total_gastos_semana),
        ("Utilidad/Pérdida", utilidad_semana),
        ("Cuentas por Cobrar Pendiente", total_cxc_pendiente_semana),
        ("Deudas Pendientes", total_deuda_semana),
    ]
    
    for concepto, monto in datos_resumen:
        row += 1
        ws_resumen['A' + str(row)] = concepto
        ws_resumen['B' + str(row)] = monto
        ws_resumen['B' + str(row)].number_format = '$#,##0.00'
        for col in ['A', 'B']:
            ws_resumen[col + str(row)].border = border
    
    ws_resumen.column_dimensions['A'].width = 35
    ws_resumen.column_dimensions['B'].width = 15
    
    # === HOJA 2: GASTOS ===
    ws_gastos = wb.create_sheet("Gastos", 1)
    
    gastos = Gasto.objects.filter(
        fecha__gte=week_start,
        fecha__lte=today
    ).order_by('-fecha')
    
    encabezados_gastos = ["Fecha", "Tipo", "Monto", "Categoría", "Proveedor", "Estado", "Centro de Costo"]
    for col_num, encabezado in enumerate(encabezados_gastos, 1):
        cell = ws_gastos.cell(row=1, column=col_num)
        cell.value = encabezado
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(horizontal="center")
    
    for row_num, gasto in enumerate(gastos, 2):
        ws_gastos.cell(row=row_num, column=1).value = gasto.fecha.strftime('%d/%m/%Y')
        ws_gastos.cell(row=row_num, column=2).value = gasto.tipo
        ws_gastos.cell(row=row_num, column=3).value = gasto.monto
        ws_gastos.cell(row=row_num, column=3).number_format = '$#,##0.00'
        ws_gastos.cell(row=row_num, column=4).value = gasto.categoria.nombre if gasto.categoria else "N/A"
        ws_gastos.cell(row=row_num, column=5).value = gasto.proveedor or ""
        ws_gastos.cell(row=row_num, column=6).value = "PAGADO" if gasto.pagado else "PENDIENTE"
        ws_gastos.cell(row=row_num, column=7).value = gasto.centro_costo
        
        for col in range(1, 8):
            ws_gastos.cell(row=row_num, column=col).border = border
    
    for col_num in range(1, 8):
        ws_gastos.column_dimensions[get_column_letter(col_num)].width = 15
    
    # === HOJA 3: CUENTAS POR COBRAR ===
    ws_cxc = wb.create_sheet("Cuentas por Cobrar", 2)
    
    cxc = CuentaPorCobrar.objects.filter(
        fecha_emision__gte=week_start,
        fecha_emision__lte=today
    ).order_by('-fecha_emision')
    
    encabezados_cxc = ["Cliente", "Monto", "Saldo Restante", "Factura", "Fecha Emisión", "Vencimiento", "Estado"]
    for col_num, encabezado in enumerate(encabezados_cxc, 1):
        cell = ws_cxc.cell(row=1, column=col_num)
        cell.value = encabezado
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(horizontal="center")
    
    for row_num, cuenta in enumerate(cxc, 2):
        ws_cxc.cell(row=row_num, column=1).value = cuenta.cliente.nombre if cuenta.cliente else "N/A"
        ws_cxc.cell(row=row_num, column=2).value = cuenta.monto
        ws_cxc.cell(row=row_num, column=2).number_format = '$#,##0.00'
        ws_cxc.cell(row=row_num, column=3).value = cuenta.saldo_restante
        ws_cxc.cell(row=row_num, column=3).number_format = '$#,##0.00'
        ws_cxc.cell(row=row_num, column=4).value = cuenta.factura or ""
        ws_cxc.cell(row=row_num, column=5).value = cuenta.fecha_emision.strftime('%d/%m/%Y')
        ws_cxc.cell(row=row_num, column=6).value = cuenta.fecha_vencimiento.strftime('%d/%m/%Y')
        ws_cxc.cell(row=row_num, column=7).value = "PAGADO" if cuenta.pagado else "PENDIENTE"
        
        for col in range(1, 8):
            ws_cxc.cell(row=row_num, column=col).border = border
    
    for col_num in range(1, 8):
        ws_cxc.column_dimensions[get_column_letter(col_num)].width = 15
    
    # === HOJA 4: DEUDAS ===
    ws_deudas = wb.create_sheet("Deudas", 3)
    
    deudas = Deuda.objects.all().order_by('-creado')
    
    encabezados_deudas = ["Institución", "Monto Original", "Saldo", "Tasa Interés (%)", "Fecha Inicio", "Estado"]
    for col_num, encabezado in enumerate(encabezados_deudas, 1):
        cell = ws_deudas.cell(row=1, column=col_num)
        cell.value = encabezado
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(horizontal="center")
    
    for row_num, deuda in enumerate(deudas, 2):
        ws_deudas.cell(row=row_num, column=1).value = deuda.institucion
        ws_deudas.cell(row=row_num, column=2).value = deuda.monto_inicial
        ws_deudas.cell(row=row_num, column=2).number_format = '$#,##0.00'
        ws_deudas.cell(row=row_num, column=3).value = deuda.saldo_insoluto
        ws_deudas.cell(row=row_num, column=3).number_format = '$#,##0.00'
        ws_deudas.cell(row=row_num, column=4).value = deuda.tasa_interes_anual
        ws_deudas.cell(row=row_num, column=5).value = deuda.fecha_inicio.strftime('%d/%m/%Y')
        ws_deudas.cell(row=row_num, column=6).value = deuda.estado
        
        for col in range(1, 7):
            ws_deudas.cell(row=row_num, column=col).border = border
    
    for col_num in range(1, 7):
        ws_deudas.column_dimensions[get_column_letter(col_num)].width = 15
    
    # === HOJA 5: INGRESOS (VENTAS) ===
    ws_ingresos = wb.create_sheet("Ingresos", 4)
    
    ventas = Venta.objects.filter(
        fecha__gte=week_start,
        fecha__lte=today,
        estado='COMPLETADA'
    ).order_by('-fecha').prefetch_related('cliente', 'detalles')
    
    encabezados_ingresos = ["Fecha", "Cliente", "Productos", "Total", "Boleta", "Estado"]
    for col_num, encabezado in enumerate(encabezados_ingresos, 1):
        cell = ws_ingresos.cell(row=1, column=col_num)
        cell.value = encabezado
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(horizontal="center")
    
    for row_num, venta in enumerate(ventas, 2):
        ws_ingresos.cell(row=row_num, column=1).value = venta.fecha.strftime('%d/%m/%Y %H:%M')
        ws_ingresos.cell(row=row_num, column=2).value = venta.cliente.nombre if venta.cliente else venta.cliente_nombre or "Cliente Anónimo"
        
        productos = ", ".join([dv.producto.nombre for dv in venta.detalles.all() if dv.producto])
        ws_ingresos.cell(row=row_num, column=3).value = productos
        
        ws_ingresos.cell(row=row_num, column=4).value = venta.total
        ws_ingresos.cell(row=row_num, column=4).number_format = '$#,##0.00'
        ws_ingresos.cell(row=row_num, column=5).value = f"#{venta.numero_boleta}" if venta.numero_boleta else "N/A"
        ws_ingresos.cell(row=row_num, column=6).value = venta.estado
        
        for col in range(1, 7):
            ws_ingresos.cell(row=row_num, column=col).border = border
    
    for col_num in range(1, 7):
        ws_ingresos.column_dimensions[get_column_letter(col_num)].width = 15
    
    # Preparar respuesta
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="Finanzas_Semana_{week_start.strftime("%d_%m_%Y")}.xlsx"'
    
    wb.save(response)
    return response


@staff_member_required(login_url='/login/')
def cuenta_por_cobrar_crear(request):
    if request.method == 'POST':
        form = CuentaPorCobrarForm(request.POST)
        if form.is_valid():
            cxc = form.save(commit=False)
            if cxc.pagado and not cxc.fecha_pago:
                cxc.fecha_pago = date.today()
            if cxc.saldo_restante <= 0:
                cxc.pagado = True
            cxc.save()
            return redirect('panel_finanzas')
    else:
        form = CuentaPorCobrarForm()
    return render(request, 'tienda/formulario_gasto.html', {'form': form, 'accion': 'Agregar Cuenta por Cobrar', 'boton_text': 'Guardar Cuenta'} )


@staff_member_required(login_url='/login/')
def cuenta_por_cobrar_editar(request, pk):
    cuenta = get_object_or_404(CuentaPorCobrar, pk=pk)
    if request.method == 'POST':
        form = CuentaPorCobrarForm(request.POST, instance=cuenta)
        if form.is_valid():
            cxc = form.save(commit=False)
            if cxc.pagado and not cxc.fecha_pago:
                cxc.fecha_pago = date.today()
            if cxc.saldo_restante <= 0:
                cxc.pagado = True
            cxc.save()
            return redirect('panel_finanzas')
    else:
        form = CuentaPorCobrarForm(instance=cuenta)
    return render(request, 'tienda/formulario_gasto.html', {'form': form, 'accion': 'Editar Cuenta por Cobrar', 'boton_text': 'Guardar Cuenta'} )


@staff_member_required(login_url='/login/')
def cuenta_por_cobrar_eliminar(request, pk):
    cuenta = get_object_or_404(CuentaPorCobrar, pk=pk)
    if request.method == 'POST':
        cuenta.delete()
        return redirect('panel_finanzas')
    return render(request, 'tienda/confirmar_eliminar.html', {'gasto': cuenta})


@staff_member_required(login_url='/login/')
def cuenta_por_cobrar_marcar_pagado(request, pk):
    cuenta = get_object_or_404(CuentaPorCobrar, pk=pk)
    if request.method == 'POST':
        cuenta.pagado = True
        cuenta.saldo_restante = 0
        cuenta.fecha_pago = date.today()
        cuenta.save()
    return redirect('panel_finanzas')


@staff_member_required(login_url='/login/')
def deuda_crear(request):
    if request.method == 'POST':
        form = DeudaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('panel_finanzas')
    else:
        form = DeudaForm()
    return render(request, 'tienda/formulario_gasto.html', {'form': form, 'accion': 'Agregar Deuda', 'boton_text': 'Guardar Deuda'})


@staff_member_required(login_url='/login/')
def deuda_editar(request, pk):
    deuda = get_object_or_404(Deuda, pk=pk)
    if request.method == 'POST':
        form = DeudaForm(request.POST, instance=deuda)
        if form.is_valid():
            form.save()
            return redirect('panel_finanzas')
    else:
        form = DeudaForm(instance=deuda)
    return render(request, 'tienda/formulario_gasto.html', {'form': form, 'accion': 'Editar Deuda', 'boton_text': 'Guardar Deuda'})


@staff_member_required(login_url='/login/')
def deuda_eliminar(request, pk):
    deuda = get_object_or_404(Deuda, pk=pk)
    if request.method == 'POST':
        deuda.delete()
        return redirect('panel_finanzas')
    return render(request, 'tienda/confirmar_eliminar.html', {'gasto': deuda})


@staff_member_required(login_url='/login/')
@staff_member_required(login_url='/login/')
def cierre_caja_manual(request):
    """Cierre manual de caja con rango de fechas flexible."""
    if request.method == 'POST':
        fecha_inicio_str = request.POST.get('fecha_inicio', '')
        fecha_fin_str = request.POST.get('fecha_fin', '')
        notas = request.POST.get('notas', '').strip()
        
        try:
            fecha_inicio = datetime.strptime(fecha_inicio_str, '%Y-%m-%d').date()
            fecha_fin = datetime.strptime(fecha_fin_str, '%Y-%m-%d').date()
            
            # Validar rango
            if fecha_inicio > fecha_fin:
                fecha_inicio, fecha_fin = fecha_fin, fecha_inicio
            
            # Calcular ingresos y gastos en el rango
            ingresos = Venta.objects.filter(
                fecha__date__gte=fecha_inicio,
                fecha__date__lte=fecha_fin,
                estado='COMPLETADA'
            ).aggregate(total=Sum('total'))['total'] or 0
            
            gastos = Gasto.objects.filter(
                fecha__gte=fecha_inicio,
                fecha__lte=fecha_fin
            ).aggregate(total=Sum('monto'))['total'] or 0
            
            utilidad = ingresos - gastos
            
            # Guardar cierre
            cierre = CierreCaja.objects.create(
                fecha=date.today(),
                fecha_inicio=fecha_inicio,
                fecha_fin=fecha_fin,
                ingresos=ingresos,
                gastos=gastos,
                utilidad=utilidad,
                notas=notas,
            )
            
            return redirect('panel_finanzas')
        except (ValueError, AttributeError):
            pass
    
    return render(request, 'tienda/cierre_caja_manual.html', {
        'fecha_hoy': date.today(),
    })

@staff_member_required(login_url='/login/')
def gasto_crear(request):
    if request.method == 'POST':
        form = GastoForm(request.POST)
        if form.is_valid():
            gasto = form.save(commit=False)
            if gasto.pagado and not gasto.fecha_pago:
                gasto.fecha_pago = date.today()
            if not gasto.pagado:
                gasto.fecha_pago = None
            gasto.save()
            return redirect('panel_finanzas')
    else:
        form = GastoForm()
    return render(request, 'tienda/formulario_gasto.html', {'form': form, 'accion': 'Agregar Gasto'})

@staff_member_required(login_url='/login/')
def gasto_editar(request, pk):
    gasto = get_object_or_404(Gasto, pk=pk)
    if request.method == 'POST':
        form = GastoForm(request.POST, instance=gasto)
        if form.is_valid():
            gasto = form.save(commit=False)
            if gasto.pagado and not gasto.fecha_pago:
                gasto.fecha_pago = date.today()
            if not gasto.pagado:
                gasto.fecha_pago = None
            gasto.save()
            return redirect('panel_finanzas')
    else:
        form = GastoForm(instance=gasto)
    return render(request, 'tienda/formulario_gasto.html', {'form': form, 'accion': 'Editar Gasto'})

@staff_member_required(login_url='/login/')
def gasto_eliminar(request, pk):
    gasto = get_object_or_404(Gasto, pk=pk)
    if request.method == 'POST':
        gasto.delete()
        return redirect('panel_finanzas')
    return render(request, 'tienda/confirmar_eliminar.html', {'gasto': gasto})

@staff_member_required(login_url='/login/')
def gasto_marcar_pagado(request, pk):
    gasto = get_object_or_404(Gasto, pk=pk)
    if request.method == 'POST':
        gasto.pagado = True
        gasto.fecha_pago = date.today()
        gasto.save()
    return redirect('panel_finanzas')

# ===========================
# VISTAS DE GESTIÓN DE CLIENTES
# ===========================

@staff_member_required(login_url='/login/')
def panel_clientes(request):
    """Panel de clientes optimizado con búsqueda y métricas."""
    busqueda = request.GET.get('q', '').strip()
    
    # Usamos annotate para evitar N+1 queries al calcular boletas y total de compras
    from django.db import models
    clientes = Cliente.objects.annotate(
        num_boletas=models.Count('venta', filter=Q(venta__estado='COMPLETADA')),
        total_compras=models.Sum('venta__total', filter=Q(venta__estado='COMPLETADA'))
    ).order_by('-total_compras', 'nombre')
    
    if busqueda:
        clientes = clientes.filter(
            Q(nombre__icontains=busqueda) | 
            Q(rut__icontains=busqueda) | 
            Q(telefonos__icontains=busqueda) |
            Q(email__icontains=busqueda)
        )
    
    # Paginación
    paginator = Paginator(clientes, 15)
    page = request.GET.get('page')
    clientes_page = paginator.get_page(page)
    
    context = {
        'clientes': clientes_page,
        'total_clientes': Cliente.objects.count(),
        'busqueda': busqueda,
    }
    return render(request, 'tienda/panel_clientes.html', context)

@staff_member_required(login_url='/login/')
def cliente_crear(request):
    """Crear nuevo cliente."""
    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        rut = request.POST.get('rut', '').strip()
        email = request.POST.get('email', '').strip()
        telefono = request.POST.get('telefono', '').strip()
        direccion = request.POST.get('direccion', '').strip()
        notas = request.POST.get('notas', '').strip()
        
        if not nombre:
            return render(request, 'tienda/formulario_cliente.html', {
                'error': 'El nombre es obligatorio.',
                'accion': 'Crear Cliente'
            })
        
        telefonos = [telefono] if telefono else []
        cliente = Cliente(
            nombre=nombre,
            rut=rut,
            email=email,
            telefonos=telefonos,
            direccion=direccion,
            notas=notas,
        )
        cliente.save()
        return redirect('panel_clientes')
    
    return render(request, 'tienda/formulario_cliente.html', {'accion': 'Crear Cliente'})

@staff_member_required(login_url='/login/')
def cliente_editar(request, pk):
    """Editar cliente existente."""
    cliente = get_object_or_404(Cliente, pk=pk)
    
    if request.method == 'POST':
        cliente.nombre = request.POST.get('nombre', '').strip()
        cliente.rut = request.POST.get('rut', '').strip()
        cliente.email = request.POST.get('email', '').strip()
        cliente.direccion = request.POST.get('direccion', '').strip()
        cliente.notas = request.POST.get('notas', '').strip()
        
        # Agregar nuevo teléfono si se proporciona
        nuevo_telefono = request.POST.get('telefono', '').strip()
        if nuevo_telefono and nuevo_telefono not in cliente.telefonos:
            cliente.telefonos.append(nuevo_telefono)
        
        cliente.save()
        return redirect('cliente_boletas', pk=cliente.id)
    
    context = {
        'cliente': cliente,
        'accion': f'Editar Cliente: {cliente.nombre}',
        'es_edicion': True,
    }
    return render(request, 'tienda/formulario_cliente.html', context)

@staff_member_required(login_url='/login/')
def cliente_eliminar(request, pk):
    """Eliminar cliente."""
    cliente = get_object_or_404(Cliente, pk=pk)
    
    if request.method == 'POST':
        cliente.delete()
        return redirect('panel_clientes')
    
    return render(request, 'tienda/confirmar_eliminar.html', {'gasto': cliente})

@staff_member_required(login_url='/login/')
def cliente_boletas(request, pk):
    """Ver todas las boletas de un cliente."""
    cliente = get_object_or_404(Cliente, pk=pk)
    ventas = Venta.objects.filter(cliente=cliente).order_by('-fecha')
    
    # Estadísticas del cliente
    total_compras = ventas.aggregate(Sum('total'))['total__sum'] or 0
    num_boletas = ventas.count()
    
    context = {
        'cliente': cliente,
        'ventas': ventas,
        'total_compras': total_compras,
        'num_boletas': num_boletas,
    }
    return render(request, 'tienda/cliente_boletas.html', context)

# NUEVA FUNCIÓN: Botón verde para pasar de Cuarentena a Disponible
@staff_member_required(login_url='/login/')
def dar_alta_medica(request, pk):
    if request.method == 'POST':
        producto = get_object_or_404(Producto, pk=pk)
        producto.estado = 'DISPONIBLE' # Le damos el alta
        producto.save()
    return redirect('panel_admin')

@staff_member_required(login_url='/login/')
def producto_crear(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('panel_admin')
    else:
        form = ProductoForm()
    return render(request, 'tienda/formulario_producto.html', {'form': form, 'accion': 'Crear Nuevo'})

@staff_member_required(login_url='/login/')
def producto_editar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            return redirect('panel_admin')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'tienda/formulario_producto.html', {'form': form, 'accion': 'Editar', 'producto': producto})

@staff_member_required(login_url='/login/')
def producto_eliminar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        producto.delete()
        return redirect('panel_admin')
    return render(request, 'tienda/confirmar_eliminar.html', {'producto': producto})

@staff_member_required(login_url='/login/')
def panel_categorias(request):
    categorias = Categoria.objects.all()
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('panel_categorias')
    else:
        form = CategoriaForm()
    return render(request, 'tienda/panel_categorias.html', {'categorias': categorias, 'form': form})

@staff_member_required(login_url='/login/')
def categoria_eliminar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        categoria.delete()
        return redirect('panel_categorias')
    return render(request, 'tienda/confirmar_eliminar.html', {'categoria': categoria})