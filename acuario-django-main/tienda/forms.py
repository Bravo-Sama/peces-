from django import forms
from .models import Producto, Categoria, Gasto, CuentaPorCobrar, Deuda

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = '__all__' # Usamos todos los campos del modelo
        
        # Le ponemos clases de Bootstrap a cada input para que se vea moderno
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Pez Oscar'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'precio': forms.NumberInput(attrs={'class': 'form-control'}),
            'imagen': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'naturaleza': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'tipo_agua': forms.Select(attrs={'class': 'form-select'}),
            'ph_min': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'ph_max': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'temp_min': forms.NumberInput(attrs={'class': 'form-control'}),
            'temp_max': forms.NumberInput(attrs={'class': 'form-control'}),
            'litros_necesarios': forms.NumberInput(attrs={'class': 'form-control'}),
        }
class GastoForm(forms.ModelForm):
    class Meta:
        model = Gasto
        fields = ['fecha', 'categoria', 'centro_costo', 'tipo', 'proveedor', 'descripcion', 'monto', 'fecha_vencimiento', 'frecuencia', 'cuenta', 'pagado', 'fecha_pago', 'notas']
        widgets = {
            'fecha': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'centro_costo': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Repuestos, Gastos de viaje, etc.'}),
            'proveedor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Frontel, Arriendo Local, AWS'}),
            'descripcion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Pago luz local mayo'}),
            'monto': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ej: 120000'}),
            'fecha_vencimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'frecuencia': forms.Select(attrs={'class': 'form-select'}),
            'cuenta': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cuenta o medio de pago'}),
            'pagado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'fecha_pago': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notas': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notas adicionales o referencia de factura'}),
        }

class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Filtros, Sustratos...'})
        }


class CuentaPorCobrarForm(forms.ModelForm):
    class Meta:
        model = CuentaPorCobrar
        fields = ['venta', 'cliente', 'factura_numero', 'fecha_emision', 'fecha_vencimiento', 'monto', 'saldo_restante', 'pagado', 'fecha_pago', 'descripcion']
        widgets = {
            'venta': forms.Select(attrs={'class': 'form-select'}),
            'cliente': forms.Select(attrs={'class': 'form-select'}),
            'factura_numero': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: B-00123'}),
            'fecha_emision': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_vencimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'monto': forms.NumberInput(attrs={'class': 'form-control'}),
            'saldo_restante': forms.NumberInput(attrs={'class': 'form-control'}),
            'pagado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'fecha_pago': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'descripcion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Descripción de la factura o boleta'}),
        }


class DeudaForm(forms.ModelForm):
    class Meta:
        model = Deuda
        fields = ['institucion', 'monto_inicial', 'tasa_interes_anual', 'cuota_mensual', 'plazo_meses', 'saldo_insoluto', 'fecha_inicio', 'fecha_ultimo_pago', 'estado', 'notas']
        widgets = {
            'institucion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Banco A, Inversor'}),
            'monto_inicial': forms.NumberInput(attrs={'class': 'form-control'}),
            'tasa_interes_anual': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'cuota_mensual': forms.NumberInput(attrs={'class': 'form-control'}),
            'plazo_meses': forms.NumberInput(attrs={'class': 'form-control'}),
            'saldo_insoluto': forms.NumberInput(attrs={'class': 'form-control'}),
            'fecha_inicio': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_ultimo_pago': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'notas': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notas adicionales del crédito'}),
        }
