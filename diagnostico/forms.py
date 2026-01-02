
from django import forms
from .models import Dimension, Cuestionario, Respuesta, OpcionPregunta

# 1. DimensionForm
class DimensionForm(forms.ModelForm):
	class Meta:
		model = Dimension
		fields = '__all__'

# 2. CuestionarioForm
class CuestionarioForm(forms.ModelForm):
	class Meta:
		model = Cuestionario
		fields = []  # Se crea automáticamente, sin input del usuario

# 3. RespuestaForm
class RespuestaForm(forms.ModelForm):
	class Meta:
		model = Respuesta
		fields = ['texto_respuesta', 'opcion']

	def __init__(self, *args, **kwargs):
		pregunta = kwargs.pop('pregunta', None)
		super().__init__(*args, **kwargs)
		if pregunta:
			if hasattr(pregunta, 'tipo') and pregunta.tipo == 'opcion':
				self.fields['opcion'].queryset = OpcionPregunta.objects.filter(pregunta=pregunta)
				self.fields['opcion'].required = True
				self.fields['texto_respuesta'].widget = forms.HiddenInput()
			else:
				self.fields['opcion'].widget = forms.HiddenInput()
				self.fields['texto_respuesta'].required = True
