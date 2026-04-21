from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # --- PÁGINAS PÚBLICAS ---
    path('', views.catalogo, name='catalogo'),
    path('calculadora/', views.calculadora_acuario, name='calculadora'),
    
    # --- SISTEMA DE LOGIN PERSONALIZADO ---
    path('login/', auth_views.LoginView.as_view(template_name='tienda/login.html', redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),

    # --- RUTAS DEL PANEL DE ADMINISTRADOR ---
    path('panel/', views.panel_admin, name='panel_admin'),
    path('panel/crear/', views.producto_crear, name='producto_crear'),
    path('panel/editar/<int:pk>/', views.producto_editar, name='producto_editar'),
    path('panel/eliminar/<int:pk>/', views.producto_eliminar, name='producto_eliminar'),
    
    # --- RUTAS DE CLIENTES ---
    path('panel/clientes/', views.panel_clientes, name='panel_clientes'),
    path('panel/clientes/crear/', views.cliente_crear, name='cliente_crear'),
    path('panel/clientes/editar/<int:pk>/', views.cliente_editar, name='cliente_editar'),
    path('panel/clientes/eliminar/<int:pk>/', views.cliente_eliminar, name='cliente_eliminar'),
    path('panel/clientes/<int:pk>/boletas/', views.cliente_boletas, name='cliente_boletas'),
    
    # --- RUTAS DE FINANZAS ---
    path('panel/finanzas/', views.panel_finanzas, name='panel_finanzas'),
    path('panel/finanzas/exportar/', views.exportar_finanzas_excel, name='exportar_finanzas_excel'),
    path('panel/finanzas/crear/', views.gasto_crear, name='gasto_crear'),
    path('panel/finanzas/editar/<int:pk>/', views.gasto_editar, name='gasto_editar'),
    path('panel/finanzas/eliminar/<int:pk>/', views.gasto_eliminar, name='gasto_eliminar'),
    path('panel/finanzas/pagar/<int:pk>/', views.gasto_marcar_pagado, name='gasto_marcar_pagado'),
    path('panel/finanzas/cobrar/crear/', views.cuenta_por_cobrar_crear, name='cuenta_por_cobrar_crear'),
    path('panel/finanzas/cobrar/editar/<int:pk>/', views.cuenta_por_cobrar_editar, name='cuenta_por_cobrar_editar'),
    path('panel/finanzas/cobrar/eliminar/<int:pk>/', views.cuenta_por_cobrar_eliminar, name='cuenta_por_cobrar_eliminar'),
    path('panel/finanzas/cobrar/pagado/<int:pk>/', views.cuenta_por_cobrar_marcar_pagado, name='cuenta_por_cobrar_marcar_pagado'),
    path('panel/finanzas/deuda/crear/', views.deuda_crear, name='deuda_crear'),
    path('panel/finanzas/deuda/editar/<int:pk>/', views.deuda_editar, name='deuda_editar'),
    path('panel/finanzas/deuda/eliminar/<int:pk>/', views.deuda_eliminar, name='deuda_eliminar'),
    path('panel/finanzas/cierre-manual/', views.cierre_caja_manual, name='cierre_caja_manual'),
    path('pedido/guardar/', views.guardar_pedido, name='guardar_pedido'),
    path('pedido/confirmacion/<int:pk>/', views.confirmacion_pedido, name='confirmacion_pedido'),
    
    # NUEVA RUTA: Botón para finalizar cuarentena/crecimiento
    path('panel/alta-medica/<int:pk>/', views.dar_alta_medica, name='dar_alta_medica'),
    
    # --- RUTAS DE CATEGORÍAS ---
    path('panel/categorias/', views.panel_categorias, name='panel_categorias'),
    path('panel/categorias/eliminar/<int:pk>/', views.categoria_eliminar, name='categoria_eliminar'),
]