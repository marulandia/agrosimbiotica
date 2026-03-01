"""
Formularios para caracterización productiva.
Los campos deben coincidir con los del modelo CaracterizacionProductiva.
"""
from django import forms
from .models import CaracterizacionProductiva, EspecieProducida


class CaracterizacionProductivaForm(forms.ModelForm):
    """Formulario para el paso 4: comercialización."""

    class Meta:
        model = CaracterizacionProductiva
        fields = [
            'comercializacion_interna',
            'comercializacion_externa',
            'alcance_geografico',
            'regiones_comercializacion',
        ]
        widgets = {
            'comercializacion_interna': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'comercializacion_externa': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'alcance_geografico': forms.RadioSelect(),
        }


class EspecieProducidaForm(forms.ModelForm):
    """Formulario para especies producidas."""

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
