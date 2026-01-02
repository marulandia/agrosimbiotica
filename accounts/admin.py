from django.contrib import admin
from .models import EmpresaProfile, Establecimiento

@admin.register(EmpresaProfile)
class EmpresaProfileAdmin(admin.ModelAdmin):
	list_display = ('nombre', 'empresa', 'rol', 'rol_otro', 'macrosector', 'correo', 'region', 'provincia', 'comuna')
	search_fields = ('nombre', 'empresa', 'correo')
	list_filter = ('rol', 'macrosector', 'region', 'provincia', 'comuna')
	ordering = ('nombre',)

@admin.register(Establecimiento)
class EstablecimientoAdmin(admin.ModelAdmin):
	list_display = ('nombre_establecimiento', 'empresa', 'direccion', 'comuna', 'region', 'provincia', 'tipo_establecimiento')
	search_fields = ('nombre_establecimiento', 'empresa__nombre')
	list_filter = ('region', 'provincia', 'comuna', 'tipo_establecimiento')
	ordering = ('nombre_establecimiento',)
