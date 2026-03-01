"""
Formularios para caracterización productiva
"""
from django import forms
from .models import CaracterizacionProductiva, EspecieProducida, TemporalidadProductiva, ResiduoDerivado


class CaracterizacionProductivaForm(forms.ModelForm):
    """Formulario base para caracterización productiva"""
    
    class Meta:
        model = CaracterizacionProductiva
        fields = [
            'tipo_comercializacion',
            'alcance_comercializacion',
            'regiones_comercializacion',
        ]
        widgets = {
            'tipo_comercializacion': forms.RadioSelect(),
            'alcance_comercializacion': forms.RadioSelect(),
        }


class EspecieProducidaForm(forms.ModelForm):
    """Formulario para especies producidas"""
    
    class Meta:
        model = EspecieProducida
        fields = ['nombre_especie', 'es_otro', 'descripcion_otro', 'cantidad', 'unidad']
        widgets = {
            'nombre_especie': forms.HiddenInput(),
            'es_otro': forms.HiddenInput(),
            'descripcion_otro': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Especificar...'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0', 'step': '0.01'}),
            'unidad': forms.Select(attrs={'class': 'form-select'}),
        }
