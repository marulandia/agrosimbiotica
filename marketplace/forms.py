
from django import forms
from .models import OfertaResiduo, DemandaResiduo


class OfertaResiduoForm(forms.ModelForm):
	def __init__(self, *args, **kwargs):
		empresa = kwargs.pop('empresa', None)
		super().__init__(*args, **kwargs)
		if empresa is not None:
			self.fields['establecimiento'].queryset = empresa.establecimientos.all()
		else:
			self.fields['establecimiento'].queryset = self.fields['establecimiento'].queryset.none()
		# Opciones para tipo y subtipo (puedes personalizar)
		self.fields['tipo'] = forms.ChoiceField(choices=[
			("tipo1", "Tipo 1"),
			("tipo2", "Tipo 2"),
			("tipo3", "Tipo 3"),
		])
		self.fields['subtipo'] = forms.ChoiceField(choices=[
			("subtipo1", "Subtipo 1"),
			("subtipo2", "Subtipo 2"),
			("subtipo3", "Subtipo 3"),
		])
		self.fields['unidad'].choices = [
			("kg", "kg"),
			("ton", "ton"),
			("unidades", "unidades"),
			("m3", "m3"),
			("L", "L"),
		]

	class Meta:
		model = OfertaResiduo
		fields = [
			'establecimiento',
			'tipo',
			'subtipo',
			'descripcion',
			'cantidad',
			'unidad',
			'estado_fisico',
			'restricciones',
			'observaciones',
			'disponible',
		]

class DemandaResiduoForm(forms.ModelForm):
	def __init__(self, *args, **kwargs):
		empresa = kwargs.pop('empresa', None)
		super().__init__(*args, **kwargs)
		if empresa is not None:
			self.fields['establecimiento'].queryset = empresa.establecimientos.all()
		else:
			self.fields['establecimiento'].queryset = self.fields['establecimiento'].queryset.none()
		self.fields['tipo'] = forms.ChoiceField(choices=[
			("tipo1", "Tipo 1"),
			("tipo2", "Tipo 2"),
			("tipo3", "Tipo 3"),
		])
		self.fields['subtipo'] = forms.ChoiceField(choices=[
			("subtipo1", "Subtipo 1"),
			("subtipo2", "Subtipo 2"),
			("subtipo3", "Subtipo 3"),
		])
		self.fields['unidad'].choices = [
			("kg", "kg"),
			("ton", "ton"),
			("unidades", "unidades"),
			("m3", "m3"),
			("L", "L"),
		]
	class Meta:
		model = DemandaResiduo
		fields = [
			'establecimiento',
			'tipo',
			'subtipo',
			'descripcion',
			'requerimientos',
			'cantidad_minima',
			'unidad',
			'observaciones',
			'activa',
		]
