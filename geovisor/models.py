"""
Modelos para el Geovisor App.
Capas geoespaciales: Actores, Infraestructura, Gremios, Gobernanza, Inversión.
Nota: Usa JSONField para coordenadas {lat, lng} hasta que se instale GDAL/PostGIS.
"""
from django.db import models
from accounts.models import EmpresaProfile


# =======================================================================================
# MODELO DE OFERTA PRODUCTIVA (complementa caracterización)
# =======================================================================================

class OfertaEmpresa(models.Model):
    """
    Caracteriza QUÉ produce o QUÉ servicio ofrece específicamente la empresa.
    Complementa la clasificación económica (macrosector/sectorial/actividad).
    Se vincula con residuos generados.
    """
    TIPO_OFERTA_CHOICES = [
        ('produccion', 'Producción de bienes'),
        ('servicio', 'Oferta de servicios'),
        ('mixto', 'Ambas (producción y servicios)'),
    ]
    
    empresa = models.ForeignKey(
        EmpresaProfile,
        on_delete=models.CASCADE,
        related_name='ofertas_productivas',
        verbose_name="Empresa"
    )
    
    # Contexto económico (desde estructura_economica.json)
    macrosector = models.CharField(
        max_length=100,
        verbose_name="Macrosector"
    )
    sectorial = models.CharField(
        max_length=100,
        verbose_name="Sectorial"
    )
    actividad_economica_codigo = models.CharField(
        max_length=50,
        verbose_name="Código actividad económica"
    )
    actividad_economica_nombre = models.CharField(
        max_length=200,
        verbose_name="Actividad económica"
    )
    
    # Tipo de oferta
    tipo_oferta = models.CharField(
        max_length=20,
        choices=TIPO_OFERTA_CHOICES,
        verbose_name="Tipo de oferta"
    )
    
    # Familia de oferta (depende del sectorial)
    # Ej: "Cereales", "Frutales", "Procesamiento cárnico", "Transporte de carga"
    familia_oferta = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Familia de oferta"
    )
    
    # Producto o servicio específico
    # Ej: "Manzana", "Mermeladas", "Transporte refrigerado"
    producto_servicio = models.CharField(
        max_length=200,
        verbose_name="Producto o servicio"
    )
    
    # Detalle opcional
    detalle_opcional = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Detalle opcional"
    )
    
    # Marca si es la oferta principal de la empresa
    es_principal = models.BooleanField(
        default=False,
        verbose_name="¿Es oferta principal?"
    )
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Oferta Productiva"
        verbose_name_plural = "Ofertas Productivas"
        ordering = ['-es_principal', '-fecha_actualizacion']
    
    def __str__(self):
        return f"{self.empresa.empresa} - {self.producto_servicio}"


# =======================================================================================
# CAPA: INFRAESTRUCTURA DE RESIDUOS
# =======================================================================================

class InfraestructuraResiduo(models.Model):
    """
    Infraestructura física para gestión de residuos.
    Ejemplos: vertederos, rellenos sanitarios, plantas de transferencia, 
    plantas de valorización, centros de acopio.
    """
    TIPO_INFRAESTRUCTURA_CHOICES = [
        ('vertedero', 'Vertedero'),
        ('relleno_sanitario', 'Relleno sanitario'),
        ('planta_transferencia', 'Planta de transferencia'),
        ('planta_valorizacion', 'Planta de valorización'),
        ('centro_acopio', 'Centro de acopio'),
        ('planta_compostaje', 'Planta de compostaje'),
        ('planta_reciclaje', 'Planta de reciclaje'),
        ('otro', 'Otro'),
    ]
    
    ESTADO_CHOICES = [
        ('activo', 'Activo'),
        ('cerrado', 'Cerrado'),
        ('proyectado', 'Proyectado'),
        ('en_construccion', 'En construcción'),
    ]
    
    nombre = models.CharField(
        max_length=200,
        verbose_name="Nombre de la infraestructura"
    )
    tipo_infraestructura = models.CharField(
        max_length=50,
        choices=TIPO_INFRAESTRUCTURA_CHOICES,
        verbose_name="Tipo de infraestructura"
    )
    
    # Tipos de residuo aceptados (JSONField con lista)
    tipos_residuo_aceptados = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Tipos de residuo aceptados"
    )
    
    capacidad = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Capacidad"
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='activo',
        verbose_name="Estado"
    )
    
    # Ubicación
    region = models.CharField(max_length=100, verbose_name="Región")
    provincia = models.CharField(max_length=100, blank=True, verbose_name="Provincia")
    comuna = models.CharField(max_length=100, verbose_name="Comuna")
    direccion = models.CharField(max_length=300, blank=True, verbose_name="Dirección")
    
    # Coordenadas (hasta instalar GDAL)
    # Formato: {"lat": -33.4569, "lng": -70.6483}
    coordenadas = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Coordenadas",
        help_text='Formato: {"lat": -33.45, "lng": -70.64}'
    )
    
    # Polígono del área (opcional, formato GeoJSON simplificado)
    area_geojson = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Área (GeoJSON)"
    )
    
    # Metadatos
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    operador = models.CharField(max_length=200, blank=True, verbose_name="Operador")
    contacto = models.CharField(max_length=200, blank=True, verbose_name="Contacto")
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Infraestructura de Residuo"
        verbose_name_plural = "Infraestructura de Residuos"
        ordering = ['region', 'comuna', 'nombre']
    
    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_infraestructura_display()})"


# =======================================================================================
# CAPA: GREMIOS Y ORGANIZACIONES
# =======================================================================================

class Gremio(models.Model):
    """
    Organizaciones gremiales, asociaciones, cooperativas, sindicatos.
    Representa redes institucionales del sector productivo.
    """
    TIPO_ORGANIZACION_CHOICES = [
        ('gremio', 'Gremio'),
        ('asociacion', 'Asociación'),
        ('cooperativa', 'Cooperativa'),
        ('sindicato', 'Sindicato'),
        ('federacion', 'Federación'),
        ('camara', 'Cámara'),
        ('otro', 'Otro'),
    ]
    
    nombre = models.CharField(
        max_length=200,
        verbose_name="Nombre de la organización"
    )
    tipo_organizacion = models.CharField(
        max_length=50,
        choices=TIPO_ORGANIZACION_CHOICES,
        verbose_name="Tipo de organización"
    )
    
    # Clasificación sectorial
    macrosector = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Macrosector"
    )
    sectorial = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Sectorial"
    )
    
    # Ubicación sede principal
    region = models.CharField(max_length=100, verbose_name="Región")
    provincia = models.CharField(max_length=100, blank=True, verbose_name="Provincia")
    comuna = models.CharField(max_length=100, verbose_name="Comuna")
    direccion = models.CharField(max_length=300, blank=True, verbose_name="Dirección")
    
    coordenadas_sede = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Coordenadas sede",
        help_text='Formato: {"lat": -33.45, "lng": -70.64}'
    )
    
    ambito_territorial_geojson = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Ámbito territorial (GeoJSON)"
    )
    
    # Metadatos
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    numero_asociados = models.IntegerField(null=True, blank=True, verbose_name="N° asociados")
    contacto = models.CharField(max_length=200, blank=True, verbose_name="Contacto")
    email = models.EmailField(blank=True, verbose_name="Email")
    telefono = models.CharField(max_length=20, blank=True, verbose_name="Teléfono")
    sitio_web = models.URLField(blank=True, verbose_name="Sitio web")
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Gremio / Organización"
        verbose_name_plural = "Gremios y Organizaciones"
        ordering = ['region', 'nombre']
    
    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_organizacion_display()})"


# =======================================================================================
# CAPA: GOBERNANZA (instituciones, programas, instrumentos)
# =======================================================================================

class ElementoGobernanza(models.Model):
    """
    Elementos del ecosistema de gobernanza territorial:
    - Instituciones públicas
    - Programas
    - Instrumentos normativos
    - Mesas de gobernanza
    - Organizaciones de apoyo
    """
    TIPO_ELEMENTO_CHOICES = [
        ('institucion_publica', 'Institución pública'),
        ('programa', 'Programa'),
        ('instrumento_normativo', 'Instrumento normativo'),
        ('mesa_gobernanza', 'Mesa de gobernanza'),
        ('organizacion_apoyo', 'Organización de apoyo'),
        ('otro', 'Otro'),
    ]
    
    NIVEL_CHOICES = [
        ('local', 'Local (comunal)'),
        ('provincial', 'Provincial'),
        ('regional', 'Regional'),
        ('nacional', 'Nacional'),
        ('internacional', 'Internacional'),
    ]
    
    nombre = models.CharField(
        max_length=200,
        verbose_name="Nombre"
    )
    tipo_elemento = models.CharField(
        max_length=50,
        choices=TIPO_ELEMENTO_CHOICES,
        verbose_name="Tipo de elemento"
    )
    nivel = models.CharField(
        max_length=20,
        choices=NIVEL_CHOICES,
        verbose_name="Nivel"
    )
    
    # Ámbito temático
    tematica = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Temática"
    )
    
    # Ubicación
    region = models.CharField(max_length=100, blank=True, verbose_name="Región")
    provincia = models.CharField(max_length=100, blank=True, verbose_name="Provincia")
    comuna = models.CharField(max_length=100, blank=True, verbose_name="Comuna")
    
    coordenadas = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Coordenadas",
        help_text='Formato: {"lat": -33.45, "lng": -70.64}'
    )
    
    alcance_territorial_geojson = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Alcance territorial (GeoJSON)"
    )
    
    # Metadatos
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    institucion_responsable = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Institución responsable"
    )
    contacto = models.CharField(max_length=200, blank=True, verbose_name="Contacto")
    sitio_web = models.URLField(blank=True, verbose_name="Sitio web")
    
    fecha_inicio = models.DateField(null=True, blank=True, verbose_name="Fecha inicio")
    fecha_termino = models.DateField(null=True, blank=True, verbose_name="Fecha término")
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Elemento de Gobernanza"
        verbose_name_plural = "Elementos de Gobernanza"
        ordering = ['nivel', 'region', 'nombre']
    
    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_elemento_display()})"


# =======================================================================================
# CAPA: PROYECTOS DE INVERSIÓN
# =======================================================================================

class ProyectoInversion(models.Model):
    """
    Proyectos de inversión relacionados con economía circular, residuos,
    infraestructura productiva, energía, etc.
    """
    TIPO_PROYECTO_CHOICES = [
        ('infraestructura_residuos', 'Infraestructura de residuos'),
        ('economia_circular', 'Economía circular'),
        ('energia_renovable', 'Energía renovable'),
        ('infraestructura_productiva', 'Infraestructura productiva'),
        ('innovacion', 'Innovación'),
        ('capacitacion', 'Capacitación'),
        ('otro', 'Otro'),
    ]
    
    ESTADO_PROYECTO_CHOICES = [
        ('idea', 'Idea'),
        ('diseno', 'En diseño'),
        ('aprobado', 'Aprobado'),
        ('ejecucion', 'En ejecución'),
        ('finalizado', 'Finalizado'),
        ('suspendido', 'Suspendido'),
    ]
    
    ORIGEN_FINANCIAMIENTO_CHOICES = [
        ('publico', 'Público'),
        ('privado', 'Privado'),
        ('mixto', 'Mixto'),
        ('internacional', 'Internacional'),
    ]
    
    nombre = models.CharField(
        max_length=300,
        verbose_name="Nombre del proyecto"
    )
    tipo_proyecto = models.CharField(
        max_length=50,
        choices=TIPO_PROYECTO_CHOICES,
        verbose_name="Tipo de proyecto"
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_PROYECTO_CHOICES,
        verbose_name="Estado"
    )
    
    # Financiamiento
    origen_financiamiento = models.CharField(
        max_length=20,
        choices=ORIGEN_FINANCIAMIENTO_CHOICES,
        blank=True,
        verbose_name="Origen financiamiento"
    )
    monto_estimado = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Monto estimado (CLP)"
    )
    
    # Ubicación
    region = models.CharField(max_length=100, verbose_name="Región")
    provincia = models.CharField(max_length=100, blank=True, verbose_name="Provincia")
    comuna = models.CharField(max_length=100, verbose_name="Comuna")
    
    coordenadas = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Coordenadas",
        help_text='Formato: {"lat": -33.45, "lng": -70.64}'
    )
    
    area_influencia_geojson = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Área de influencia (GeoJSON)"
    )
    
    # Temporal
    año_inicio = models.IntegerField(null=True, blank=True, verbose_name="Año inicio")
    año_termino = models.IntegerField(null=True, blank=True, verbose_name="Año término")
    
    # Metadatos
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    entidad_ejecutora = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Entidad ejecutora"
    )
    contacto = models.CharField(max_length=200, blank=True, verbose_name="Contacto")
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Proyecto de Inversión"
        verbose_name_plural = "Proyectos de Inversión"
        ordering = ['-año_inicio', 'region', 'nombre']
    
    def __str__(self):
        return f"{self.nombre} ({self.get_estado_display()})"
