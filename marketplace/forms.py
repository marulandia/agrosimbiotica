
from django import forms
from .models import OfertaResiduo, DemandaResiduo

class OfertaResiduoForm(forms.ModelForm):
	class Meta:
		model = OfertaResiduo
		fields = [
			'establecimiento',
			'tipo',
			'cantidad',
			'unidad',
			'estado_fisico',
			'restricciones',
			'observaciones',
			'disponible',
		]

class DemandaResiduoForm(forms.ModelForm):
	class Meta:
		model = DemandaResiduo
		fields = [
			'establecimiento',
			'tipo',
			'requerimientos',
			'cantidad_minima',
			'unidad',
			'observaciones',
			'activa',
		]
