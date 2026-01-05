from django.contrib import admin
from .models import (
    OfertaEmpresa, InfraestructuraResiduo, Gremio,
    ElementoGobernanza, ProyectoInversion
)


@admin.register(OfertaEmpresa)
class OfertaEmpresaAdmin(admin.ModelAdmin):
    list_display = ['empresa', 'producto_servicio', 'tipo_oferta', 'es_principal', 'fecha_actualizacion']
    list_filter = ['tipo_oferta', 'es_principal', 'macrosector', 'sectorial']
    search_fields = ['empresa__empresa', 'producto_servicio', 'familia_oferta']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']


@admin.register(InfraestructuraResiduo)
class InfraestructuraResiduoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo_infraestructura', 'estado', 'region', 'comuna']
    list_filter = ['tipo_infraestructura', 'estado', 'region']
    search_fields = ['nombre', 'operador', 'comuna']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']


@admin.register(Gremio)
class GremioAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo_organizacion', 'region', 'numero_asociados']
    list_filter = ['tipo_organizacion', 'region', 'macrosector']
    search_fields = ['nombre', 'descripcion']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']


@admin.register(ElementoGobernanza)
class ElementoGobernanzaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo_elemento', 'nivel', 'region']
    list_filter = ['tipo_elemento', 'nivel', 'region']
    search_fields = ['nombre', 'tematica', 'institucion_responsable']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']


@admin.register(ProyectoInversion)
class ProyectoInversionAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo_proyecto', 'estado', 'monto_estimado', 'año_inicio', 'region']
    list_filter = ['tipo_proyecto', 'estado', 'origen_financiamiento', 'region']
    search_fields = ['nombre', 'descripcion', 'entidad_ejecutora']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
