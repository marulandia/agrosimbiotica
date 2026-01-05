from django.db import models
from django.contrib.auth.models import User

class EmpresaProfile(models.Model):
    actividad_economica_codigos = models.JSONField(blank=True, null=True, default=list, verbose_name="Códigos actividades económicas")
    sectorial = models.CharField(max_length=200, blank=True, null=True, verbose_name="Sectorial")
    actividades_economicas = models.JSONField(blank=True, null=True, default=list, verbose_name="Actividades económicas")
    SECTOR_PRODUCTIVO_CHOICES = [
        ("agricola", "Agrícola"),
        ("manufactura", "Manufactura"),
        ("minas_canterias", "Minas y Canterías"),
        ("energia_agua", "Energía y Agua"),
        ("construccion", "Construcción"),
        ("comercio", "Comercio"),
        ("turismo", "Turismo"),
        ("gastronomia", "Gastronomía"),
        ("transporte_comunicaciones", "Transporte y comunicaciones"),
        ("servicios_1", "Servicios 1"),
        ("servicios_2", "Servicios 2"),
    ]
    sector_productivo = models.CharField(
        max_length=100,
        choices=SECTOR_PRODUCTIVO_CHOICES,
        default="agricola",
        blank=False, null=False,
        verbose_name="Sector productivo"
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='empresa_profiles')
    nombre = models.CharField(max_length=150)  # nombre del representante/contacto (usuario)
    apellido = models.CharField(max_length=150)  # apellido del representante/contacto (usuario)
    telefono = models.CharField(max_length=50, blank=True, null=True, verbose_name="Teléfono de contacto (usuario)")
    # Datos de contacto empresa (si son distintos)
    empresa_contacto_nombre = models.CharField(max_length=150, blank=True, null=True, verbose_name="Nombre de contacto empresa")
    empresa_contacto_apellido = models.CharField(max_length=150, blank=True, null=True, verbose_name="Apellido de contacto empresa")
    empresa_contacto_email = models.EmailField(blank=True, null=True, verbose_name="Email de contacto empresa")
    empresa_contacto_telefono = models.CharField(max_length=50, blank=True, null=True, verbose_name="Teléfono de contacto empresa")
    empresa = models.CharField(max_length=200)  # razón social o nombre comercial
    ROL_CHOICES = [
        ("extraccion_primaria", "Extracción primaria"),
        ("productor", "Productor"),
        ("packing", "Packing"),
        ("industrial_transformador", "Industrial o Transformador"),
        ("acopio_almacenamiento", "Acopio o almacenamiento"),
        ("logistica", "Logística"),
        ("distribuidor", "Distribuidor"),
        ("comercializador", "Comercializador"),
        ("usuario_consumidor_final", "Usuario o consumidor final"),
        ("gestor_residuos", "Gestor de residuos"),
        ("servicios", "Servicios"),
        ("otro", "Otro"),
        ("mixto", "Mixto"),
    ]
    rol = models.CharField(
        max_length=100,
        choices=ROL_CHOICES,
        blank=False, null=False, verbose_name="Rol principal"
    )
    roles_secundarios = models.JSONField(blank=True, null=True, default=list, verbose_name="Roles secundarios")
    rol_otro = models.CharField(max_length=100, blank=True, null=True, verbose_name="Especificar si rol=Otro")
    MACROSECTOR_CHOICES = [
        ("agricultura", "Agricultura, servicios agrícolas, caza, pesca y silvicultura"),
        ("minas", "Minas, canteras y petróleo"),
        ("industria_manufacturera", "Industria manufacturera"),
    ]
    macrosector = models.CharField(
        max_length=100,
        choices=MACROSECTOR_CHOICES,
        default="agricultura",
        blank=False, null=False,
        verbose_name="Macrosector"
    )
    correo = models.EmailField()  # email de contacto (usuario)
    region = models.CharField(max_length=150)  # ubicación territorial
    provincia = models.CharField(max_length=150)  # ubicación territorial
    comuna = models.CharField(max_length=150)  # ubicación territorial
    calle_numero = models.CharField(max_length=255)  # dirección física
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.empresa

class Establecimiento(models.Model):
    TIPO_ESTABLECIMIENTO_CHOICES = [
        ("casa_matriz", "Casa Matriz"),
        ("planta_produccion", "Planta de producción"),
        ("planta_procesamiento", "Planta de procesamiento primario"),
        ("bodega", "Bodega"),
        ("centro_distribucion", "Centro de distribución"),
        ("oficina_comercial", "Oficina comercial"),
        ("punto_venta", "Punto de venta"),
        ("otro", "Otro"),
    ]
    empresa = models.ForeignKey(EmpresaProfile, on_delete=models.CASCADE, related_name='establecimientos')
    nombre_establecimiento = models.CharField(max_length=200)
    direccion = models.CharField(max_length=255)
    comuna = models.CharField(max_length=100, blank=True)
    region = models.CharField(max_length=100, blank=True)
    provincia = models.CharField(max_length=100, blank=True)
    tipo_establecimiento = models.CharField(max_length=100, choices=TIPO_ESTABLECIMIENTO_CHOICES, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre_establecimiento} ({self.empresa.empresa})"


# ==========================================
# DIAGNÓSTICO PRODUCTIVO Y GESTIÓN DE RESIDUOS
# ==========================================

class DiagnosticoProductivo(models.Model):
    """
    Diagnóstico de caracterización productiva y generación de residuos
    Vinculado a una empresa o establecimiento específico
    """
    ESTADO_CHOICES = [
        ('iniciado', 'Iniciado'),
        ('roles_validados', 'Roles Validados'),
        ('espacios_identificados', 'Espacios Identificados'),
        ('residuos_caracterizados', 'Residuos Caracterizados'),
        ('cuantificacion_completa', 'Cuantificación Completa'),
        ('gestion_registrada', 'Gestión Registrada'),
        ('completo', 'Completo'),
    ]
    
    empresa = models.ForeignKey(
        EmpresaProfile, 
        on_delete=models.CASCADE, 
        related_name='diagnosticos_productivos',
        verbose_name="Empresa"
    )
    establecimiento = models.ForeignKey(
        'Establecimiento', 
        on_delete=models.CASCADE, 
        related_name='diagnosticos_productivos',
        blank=True, null=True,
        verbose_name="Establecimiento"
    )
    estado = models.CharField(max_length=50, choices=ESTADO_CHOICES, default='iniciado')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    # Roles validados/corregidos por el usuario
    roles_validados = models.JSONField(default=list, blank=True, verbose_name="Roles validados")
    
    # Metadata
    observaciones = models.TextField(blank=True, verbose_name="Observaciones generales")
    
    class Meta:
        verbose_name = "Diagnóstico Productivo"
        verbose_name_plural = "Diagnósticos Productivos"
        ordering = ['-fecha_actualizacion']
    
    def __str__(self):
        return f"Diagnóstico {self.empresa.empresa} - {self.get_estado_display()}"


class EspacioOperativo(models.Model):
    """
    Espacios físicos u operativos donde la empresa realiza actividades
    """
    TIPO_ESPACIO_CHOICES = [
        ('campo', 'Campo/Predio'),
        ('planta_produccion', 'Planta de producción'),
        ('planta_procesamiento', 'Planta de procesamiento'),
        ('bodega', 'Bodega/Almacenamiento'),
        ('centro_distribucion', 'Centro de distribución'),
        ('punto_venta', 'Punto de venta'),
        ('oficina', 'Oficina'),
        ('taller', 'Taller'),
        ('laboratorio', 'Laboratorio'),
        ('cocina', 'Cocina/Área de preparación'),
        ('sala_ventas', 'Sala de ventas'),
        ('packing', 'Packing'),
        ('frigorífico', 'Frigorífico/Cámara fría'),
        ('otro', 'Otro'),
    ]
    
    diagnostico = models.ForeignKey(
        DiagnosticoProductivo, 
        on_delete=models.CASCADE, 
        related_name='espacios_operativos'
    )
    tipo = models.CharField(max_length=50, choices=TIPO_ESPACIO_CHOICES)
    nombre_custom = models.CharField(max_length=200, blank=True, verbose_name="Nombre específico")
    descripcion = models.TextField(blank=True, verbose_name="Descripción del espacio")
    
    # Superficie aproximada (opcional)
    superficie_m2 = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True,
        verbose_name="Superficie (m²)"
    )
    
    class Meta:
        verbose_name = "Espacio Operativo"
        verbose_name_plural = "Espacios Operativos"
    
    def __str__(self):
        if self.nombre_custom:
            return f"{self.get_tipo_display()} - {self.nombre_custom}"
        return self.get_tipo_display()


class ResiduoGenerado(models.Model):
    """
    Residuos generados por la empresa en sus espacios operativos
    """
    TIPO_RESIDUO_CHOICES = [
        # Orgánicos
        ('organico_vegetal', 'Orgánico vegetal'),
        ('organico_animal', 'Orgánico animal'),
        ('organico_mixto', 'Orgánico mixto'),
        
        # Envases y embalajes
        ('carton', 'Cartón'),
        ('papel', 'Papel'),
        ('plastico_pet', 'Plástico PET'),
        ('plastico_hdpe', 'Plástico HDPE'),
        ('plastico_pvc', 'Plástico PVC'),
        ('plastico_ldpe', 'Plástico LDPE'),
        ('plastico_pp', 'Plástico PP'),
        ('plastico_ps', 'Plástico PS'),
        ('plastico_otros', 'Plástico otros'),
        ('vidrio', 'Vidrio'),
        ('metal_acero', 'Metal (acero)'),
        ('metal_aluminio', 'Metal (aluminio)'),
        ('metal_otros', 'Metal (otros)'),
        ('madera', 'Madera'),
        ('textil', 'Textil'),
        
        # Peligrosos
        ('quimico_agrochemical', 'Químico agroquímico'),
        ('quimico_limpieza', 'Químico de limpieza'),
        ('aceite_usado', 'Aceite usado'),
        ('bateria', 'Baterías'),
        ('luminaria', 'Luminarias/Ampolletas'),
        ('residuo_sanitario', 'Residuo sanitario'),
        
        # Electrónicos
        ('raee', 'RAEE (Residuos electrónicos)'),
        
        # Otros
        ('inertes', 'Inertes (escombros, tierra)'),
        ('neumaticos', 'Neumáticos'),
        ('otro', 'Otro'),
    ]
    
    UNIDAD_MEDIDA_CHOICES = [
        ('kg', 'Kilogramos'),
        ('ton', 'Toneladas'),
        ('m3', 'Metros cúbicos'),
        ('litros', 'Litros'),
        ('unidades', 'Unidades'),
    ]
    
    ORDEN_MAGNITUD_CHOICES = [
        ('< 10', 'Menos de 10'),
        ('10-50', '10 a 50'),
        ('50-100', '50 a 100'),
        ('100-500', '100 a 500'),
        ('500-1000', '500 a 1,000'),
        ('> 1000', 'Más de 1,000'),
    ]
    
    diagnostico = models.ForeignKey(
        DiagnosticoProductivo, 
        on_delete=models.CASCADE, 
        related_name='residuos_generados'
    )
    espacio = models.ForeignKey(
        EspacioOperativo, 
        on_delete=models.SET_NULL, 
        related_name='residuos',
        blank=True, null=True,
        verbose_name="Espacio donde se genera"
    )
    
    tipo = models.CharField(max_length=50, choices=TIPO_RESIDUO_CHOICES)
    descripcion_custom = models.CharField(max_length=200, blank=True, verbose_name="Descripción específica")
    
    # Cuantificación
    cantidad_estimada = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True,
        verbose_name="Cantidad estimada"
    )
    unidad_medida = models.CharField(max_length=20, choices=UNIDAD_MEDIDA_CHOICES, default='kg')
    orden_magnitud = models.CharField(max_length=20, choices=ORDEN_MAGNITUD_CHOICES, blank=True)
    periodicidad = models.CharField(
        max_length=50, 
        blank=True,
        help_text="Ej: mensual, semanal, anual"
    )
    
    # Características
    es_peligroso = models.BooleanField(default=False, verbose_name="¿Es residuo peligroso?")
    es_reciclable = models.BooleanField(default=False, verbose_name="¿Es reciclable?")
    
    # Derivación automática
    derivado_de_actividad = models.CharField(
        max_length=200, 
        blank=True,
        help_text="Actividad económica que genera este residuo"
    )
    
    class Meta:
        verbose_name = "Residuo Generado"
        verbose_name_plural = "Residuos Generados"
    
    def __str__(self):
        return f"{self.get_tipo_display()} - {self.diagnostico.empresa.empresa}"


class GestionResiduo(models.Model):
    """
    Gestión actual que la empresa da a sus residuos
    """
    TIPO_GESTION_CHOICES = [
        ('reuso_interno', 'Reúso interno'),
        ('reciclaje_externo', 'Reciclaje externo'),
        ('compostaje', 'Compostaje'),
        ('valorizacion_energetica', 'Valorización energética'),
        ('disposicion_final', 'Disposición final (vertedero)'),
        ('tratamiento_especial', 'Tratamiento especial'),
        ('acopio_temporal', 'Acopio temporal sin gestión'),
        ('ninguna', 'Sin gestión actual'),
        ('otro', 'Otro'),
    ]
    
    residuo = models.ForeignKey(
        ResiduoGenerado, 
        on_delete=models.CASCADE, 
        related_name='gestiones'
    )
    tipo_gestion = models.CharField(max_length=50, choices=TIPO_GESTION_CHOICES)
    descripcion = models.TextField(blank=True, verbose_name="Descripción de la gestión")
    
    # Gestor externo (si aplica)
    gestor_nombre = models.CharField(max_length=200, blank=True, verbose_name="Nombre del gestor")
    gestor_autorizado = models.BooleanField(default=False, verbose_name="¿Gestor autorizado?")
    
    # Frecuencia
    frecuencia = models.CharField(
        max_length=100, 
        blank=True,
        help_text="Ej: diaria, semanal, mensual, ocasional"
    )
    
    # Costos asociados (opcional)
    costo_mensual = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True,
        verbose_name="Costo mensual aproximado"
    )
    
    class Meta:
        verbose_name = "Gestión de Residuo"
        verbose_name_plural = "Gestiones de Residuos"
    
    def __str__(self):
        return f"{self.get_tipo_gestion_display()} - {self.residuo.get_tipo_display()}"
