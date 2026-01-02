from django.contrib import admin
from .models import Dimension, Pregunta, OpcionPregunta, Cuestionario, Respuesta

# 1. Dimension
@admin.register(Dimension)
class DimensionAdmin(admin.ModelAdmin):
	list_display = ('nombre', 'descripcion')
	search_fields = ('nombre',)
	ordering = ('nombre',)

# 2. Pregunta
@admin.register(Pregunta)
class PreguntaAdmin(admin.ModelAdmin):
	list_display = ('texto', 'dimension', 'tipo')
	search_fields = ('texto',)
	list_filter = ('dimension', 'tipo')
	ordering = ('dimension',)

# 3. OpcionPregunta
@admin.register(OpcionPregunta)
class OpcionPreguntaAdmin(admin.ModelAdmin):
	list_display = ('pregunta', 'texto', 'valor')
	search_fields = ('texto',)
	list_filter = ('pregunta',)

# 4. Cuestionario
@admin.register(Cuestionario)
class CuestionarioAdmin(admin.ModelAdmin):
	list_display = ('id', 'establecimiento', 'fecha_inicio', 'completado')
	search_fields = ('establecimiento__nombre_establecimiento',)
	list_filter = ('completado',)
	ordering = ('-fecha_inicio',)

# 5. Respuesta
@admin.register(Respuesta)
class RespuestaAdmin(admin.ModelAdmin):
	list_display = ('cuestionario', 'pregunta', 'texto_respuesta', 'opcion')
	search_fields = ('pregunta__texto', 'texto_respuesta')
	list_filter = ('pregunta',)

