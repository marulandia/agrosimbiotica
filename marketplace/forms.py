
from django import forms
from .models import OfertaResiduo, DemandaResiduo


class OfertaResiduoForm(forms.ModelForm):
	def __init__(self, *args, **kwargs):
		empresa = kwargs.pop('empresa', None)
		super().__init__(*args, **kwargs)
		if empresa is not None:
			self.fields['establecimiento'].queryset = empresa.establecimientos.all()
		else:
			# Si no se pasa empresa, no mostrar ningún establecimiento
			self.fields['establecimiento'].queryset = self.fields['establecimiento'].queryset.none()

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
