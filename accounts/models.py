# --- MODELOS PARA CAMPAÑA ANUAL AGRÍCOLA ---
from django.db import models
class CampaniaAgricola(models.Model):
    anio = models.PositiveIntegerField(verbose_name="Año de campaña")
    nombre = models.CharField(max_length=100, blank=True, verbose_name="Nombre campaña")
    establecimiento = models.ForeignKey('Establecimiento', on_delete=models.CASCADE, related_name='campanias')
    actividad_codigo = models.CharField(max_length=50, verbose_name="Actividad productiva (código JSON)")
    observaciones = models.TextField(blank=True, verbose_name="Observaciones generales")
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Campaña {self.anio} - {self.establecimiento}"

class CampaniaEspecie(models.Model):
    campania = models.ForeignKey(CampaniaAgricola, on_delete=models.CASCADE, related_name='especies')
    especie_codigo = models.CharField(max_length=50, verbose_name="Código especie (JSON)")
    especie_nombre = models.CharField(max_length=100, verbose_name="Nombre especie")
    superficie_ha = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Superficie (ha)")
    produccion = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="Producción anual")
    unidad_produccion = models.CharField(max_length=10, blank=True, verbose_name="Unidad producción")
    destino = models.CharField(max_length=30, blank=True, verbose_name="Destino principal")
    observacion = models.TextField(blank=True, verbose_name="Observación por especie")

    def __str__(self):
        return f"{self.especie_nombre} ({self.campania})"

class CampaniaEspecieTemporalidad(models.Model):
    especie = models.ForeignKey(CampaniaEspecie, on_delete=models.CASCADE, related_name='temporalidades')
    mes_inicio_siembra = models.PositiveSmallIntegerField(verbose_name="Mes inicio siembra/plantación")
    mes_inicio_cosecha = models.PositiveSmallIntegerField(verbose_name="Mes inicio cosecha")
    mes_fin_cosecha = models.PositiveSmallIntegerField(verbose_name="Mes fin cosecha")
    meses_intensidad = models.JSONField(default=list, blank=True, verbose_name="Meses mayor intensidad (lista de int)")
    cosecha_escalonada = models.BooleanField(default=False, verbose_name="¿Cosecha escalonada?")

class CampaniaLabor(models.Model):
    campania = models.ForeignKey(CampaniaAgricola, on_delete=models.CASCADE, related_name='labores')
    labor_codigo = models.CharField(max_length=50, verbose_name="Código labor (JSON)")
    labor_nombre = models.CharField(max_length=100, verbose_name="Nombre labor")
    meses_ejecucion = models.JSONField(default=list, blank=True, verbose_name="Meses ejecución (lista de int)")
    intensidad = models.CharField(max_length=10, blank=True, verbose_name="Intensidad")
    observacion = models.CharField(max_length=200, blank=True, verbose_name="Observación labor")

    def __str__(self):
        return f"{self.labor_nombre} ({self.campania})"

class CampaniaResiduo(models.Model):
    campania = models.ForeignKey(CampaniaAgricola, on_delete=models.CASCADE, related_name='residuos')
    labor_codigo = models.CharField(max_length=50, verbose_name="Código labor (JSON)")
    residuo_codigo = models.CharField(max_length=50, verbose_name="Código residuo (JSON)")
    residuo_nombre = models.CharField(max_length=100, verbose_name="Nombre residuo")
    generado = models.BooleanField(default=False, verbose_name="¿Generado?")
    cantidad = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="Cantidad")
    unidad = models.CharField(max_length=10, blank=True, verbose_name="Unidad")
    periodicidad = models.CharField(max_length=20, blank=True, verbose_name="Periodicidad")
    metodo_estimacion = models.CharField(max_length=30, blank=True, verbose_name="Método estimación")
    ler_codigo = models.CharField(max_length=20, blank=True, verbose_name="Código LER")
    ler_descripcion = models.CharField(max_length=200, blank=True, verbose_name="Descripción LER")

    def __str__(self):
        return f"{self.residuo_nombre} ({self.campania})"
# =============================
# DATOS ANUALES DE PRODUCCIÓN POR ESTABLECIMIENTO
# =============================

class ProduccionAnualEstablecimiento(models.Model):
    establecimiento = models.ForeignKey('Establecimiento', on_delete=models.CASCADE, related_name='producciones_anuales')
    anio = models.PositiveIntegerField(verbose_name="Año de producción")
    # Ejemplo de campos, puedes agregar más según necesidades
    volumen_total = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Volumen total producido (ton)")
    observaciones = models.TextField(blank=True, verbose_name="Observaciones")
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['establecimiento', 'anio']
        ordering = ['-anio']
        verbose_name = "Producción Anual de Establecimiento"
        verbose_name_plural = "Producciones Anuales de Establecimiento"

    def __str__(self):
        return f"{self.establecimiento} - {self.anio}"
# =============================
# PERFILES ESTRUCTURALES MACROSECTOR A
# =============================

SECTORIAL_PERFIL_MAP = {
    # Agrícola
    "cultivo_plantas_no_perennes": "PerfilAgricola",
    "cultivo_plantas_perennes": "PerfilAgricola",
    "propagacion_plantas": "PerfilAgricola",
    "cultivo_productos_agricolas_con_ganaderia": "PerfilAgricola",
    # Ganadero
    "ganaderia": "PerfilGanadero",
    # Servicios agrícolas
    "apoyo_agricultura_ganaderia_poscosecha": "PerfilServiciosAgricolas",
    # Forestal
    "silvicultura_otras_actividades_forestales": "PerfilForestal",
    "extraccion_madera": "PerfilForestal",
    "recoleccion_productos_forestales_no_madera": "PerfilForestal",
    "servicios_apoyo_silvicultura": "PerfilForestal",
    # Pesca
    "pesca": "PerfilPesca",
    # Acuicultura
    "acuicultura": "PerfilAcuicultura",
}

class PerfilAgricola(models.Model):
    establecimiento = models.OneToOneField('Establecimiento', on_delete=models.CASCADE, related_name='perfil_agricola')
    # Bloque 1
    nombre_unidad_productiva = models.CharField(max_length=200, verbose_name="Nombre de la unidad productiva")
    tipo_unidad_productiva = models.CharField(max_length=50, choices=[
        ("Predio", "Predio"),
        ("Parcela", "Parcela"),
        ("Invernadero", "Invernadero"),
        ("Centro de propagación", "Centro de propagación"),
        ("Otro", "Otro")
    ], verbose_name="Tipo de unidad productiva")

    # Bloque 2
    superficie_total = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Superficie total del predio (ha)")
    superficie_bajo_riego = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Superficie bajo riego (ha)")
    superficie_productiva = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Superficie actualmente productiva (ha)")
    sistema_productivo = models.CharField(max_length=30, choices=[
        ("Convencional", "Convencional"),
        ("Orgánico certificado", "Orgánico certificado"),
        ("Agroecológico", "Agroecológico"),
        ("Mixto", "Mixto")
    ], verbose_name="Sistema productivo predominante")
    certificaciones = models.JSONField(default=list, blank=True, verbose_name="Certificaciones")
    certificacion_otro = models.CharField(max_length=100, blank=True, verbose_name="Otra certificación")

    # Bloque 3
    trabajadores_permanentes = models.PositiveIntegerField(verbose_name="Nº trabajadores permanentes")
    trabajadores_temporales = models.PositiveIntegerField(verbose_name="Nº trabajadores temporales promedio por temporada")
    externaliza_labores = models.BooleanField(default=False, verbose_name="¿Externaliza labores agrícolas?")
    tiene_asesor_tecnico = models.BooleanField(default=False, verbose_name="¿Cuenta con asesor técnico permanente?")

    # Bloque 4
    bodega_insumos = models.BooleanField(default=False, verbose_name="Bodega de insumos")
    bodega_productos = models.BooleanField(default=False, verbose_name="Bodega de productos")
    packing = models.BooleanField(default=False, verbose_name="Packing")
    camara_frio = models.BooleanField(default=False, verbose_name="Cámara de frío")
    invernaderos = models.BooleanField(default=False, verbose_name="Invernaderos")
    sistema_compostaje = models.BooleanField(default=False, verbose_name="Sistema de compostaje")
    area_almacenamiento_residuos = models.BooleanField(default=False, verbose_name="Área de almacenamiento temporal de residuos")
    area_residuos_peligrosos = models.BooleanField(default=False, verbose_name="Área específica para residuos peligrosos")
    pozo_lavado_maquinaria = models.BooleanField(default=False, verbose_name="Pozo de lavado de maquinaria")
    zona_acopio_organico = models.BooleanField(default=False, verbose_name="Zona de acopio orgánico")

    # Bloque 5
    separa_residuos_origen = models.BooleanField(default=False, verbose_name="¿Se realiza separación de residuos en origen?")
    separa_residuos_peligrosos = models.BooleanField(default=False, verbose_name="¿Se separan residuos peligrosos?")
    compostaje_interno = models.BooleanField(default=False, verbose_name="¿Se realiza compostaje interno?")
    reincorpora_organicos = models.BooleanField(default=False, verbose_name="¿Se reincorporan residuos orgánicos al suelo?")
    tiene_gestor_autorizado = models.BooleanField(default=False, verbose_name="¿Cuenta con gestor autorizado para residuos?")
    nombre_gestor = models.CharField(max_length=100, blank=True, verbose_name="Nombre del gestor")
    frecuencia_retiro = models.CharField(max_length=20, blank=True, choices=[
        ("Semanal", "Semanal"),
        ("Quincenal", "Quincenal"),
        ("Mensual", "Mensual"),
        ("Eventual", "Eventual")
    ], verbose_name="Frecuencia de retiro")

    # Bloque 6
    transporte_propio = models.BooleanField(default=False, verbose_name="¿Realiza transporte propio?")
    transporte_externo = models.BooleanField(default=False, verbose_name="¿Contrata transporte externo?")
    distancia_centro_acopio = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name="Distancia promedio al centro de acopio o gestor (km)")
    distancia_mercado = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name="Distancia promedio al principal mercado (km)")

    def __str__(self):
        return f"Perfil Agrícola de {self.establecimiento}" 

class PerfilGanadero(models.Model):
    establecimiento = models.OneToOneField('Establecimiento', on_delete=models.CASCADE, related_name='perfil_ganadero')
    tipo_ganado = models.CharField(max_length=100, verbose_name="Tipo de ganado")
    cantidad_animales = models.PositiveIntegerField(verbose_name="Cantidad de animales")
    sistema_produccion = models.CharField(max_length=100, blank=True, verbose_name="Sistema de producción")
    infraestructura = models.TextField(blank=True, verbose_name="Infraestructura relevante")
    def __str__(self):
        return f"Perfil Ganadero de {self.establecimiento}"

class PerfilServiciosAgricolas(models.Model):
    establecimiento = models.OneToOneField('Establecimiento', on_delete=models.CASCADE, related_name='perfil_servicios_agricolas')
    tipo_servicio = models.CharField(max_length=100, verbose_name="Tipo de servicio")
    maquinaria = models.TextField(blank=True, verbose_name="Maquinaria disponible")
    personal = models.PositiveIntegerField(verbose_name="Personal empleado")
    def __str__(self):
        return f"Perfil Servicios Agrícolas de {self.establecimiento}"

class PerfilForestal(models.Model):
    establecimiento = models.OneToOneField('Establecimiento', on_delete=models.CASCADE, related_name='perfil_forestal')
    superficie_forestal_ha = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Superficie forestal (ha)")
    especies_forestales = models.TextField(blank=True, verbose_name="Especies forestales")
    manejo_forestal = models.CharField(max_length=100, blank=True, verbose_name="Manejo forestal")
    def __str__(self):
        return f"Perfil Forestal de {self.establecimiento}"

class PerfilPesca(models.Model):
    establecimiento = models.OneToOneField('Establecimiento', on_delete=models.CASCADE, related_name='perfil_pesca')
    tipo_pesca = models.CharField(max_length=100, verbose_name="Tipo de pesca")
    embarcaciones = models.PositiveIntegerField(verbose_name="Cantidad de embarcaciones")
    volumen_desembarque = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Volumen de desembarque anual (ton)")
    def __str__(self):
        return f"Perfil Pesca de {self.establecimiento}"

class PerfilAcuicultura(models.Model):
    establecimiento = models.OneToOneField('Establecimiento', on_delete=models.CASCADE, related_name='perfil_acuicultura')
    especie_cultivada = models.CharField(max_length=100, verbose_name="Especie cultivada principal")
    volumen_produccion = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Volumen de producción anual (ton)")
    sistema_cultivo = models.CharField(max_length=100, blank=True, verbose_name="Sistema de cultivo")
    def __str__(self):
        return f"Perfil Acuicultura de {self.establecimiento}"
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
        ("agricultura_ganaderia_silvicultura_pesca", "AGRICULTURA, GANADERÍA, SILVICULTURA Y PESCA"),
        ("explotacion_minas_canteras", "EXPLOTACIÓN DE MINAS Y CANTERAS"),
        ("industria_manufacturera", "INDUSTRIA MANUFACTURERA"),
        ("suministro_electricidad_gas_vapor_aire", "SUMINISTRO DE ELECTRICIDAD, GAS, VAPOR Y AIRE ACONDICIONADO"),
        ("suministro_agua_evacuacion_desechos_descontaminacion", "SUMINISTRO DE AGUA; EVACUACIÓN DE AGUAS RESIDUALES, GESTIÓN DE DESECHOS Y DESCONTAMINACIÓN"),
        ("construccion", "CONSTRUCCIÓN"),
        ("comercio_mayor_menor_reparacion_vehiculos", "COMERCIO AL POR MAYOR Y AL POR MENOR; REPARACIÓN DE VEHÍCULOS AUTOMOTORES Y MOTOCICLETAS"),
        ("transporte_almacenamiento", "TRANSPORTE Y ALMACENAMIENTO"),
        ("alojamiento_servicio_comidas", "ACTIVIDADES DE ALOJAMIENTO Y DE SERVICIO DE COMIDAS"),
        ("informacion_comunicaciones", "INFORMACIÓN Y COMUNICACIONES"),
        ("financieras_seguros", "ACTIVIDADES FINANCIERAS Y DE SEGUROS"),
        ("inmobiliarias", "ACTIVIDADES INMOBILIARIAS"),
        ("profesionales_cientificas_tecnicas", "ACTIVIDADES PROFESIONALES, CIENTÍFICAS Y TÉCNICAS"),
        ("servicios_administrativos_apoyo", "ACTIVIDADES DE SERVICIOS ADMINISTRATIVOS Y DE APOYO"),
        ("administracion_publica_defensa_seguridad_social", "ADMINISTRACIÓN PÚBLICA Y DEFENSA; PLANES DE SEGURIDAD SOCIAL DE AFILIACIÓN OBLIGATORIA"),
        ("ensenanza", "ENSEÑANZA"),
        ("salud_asistencia_social", "ACTIVIDADES DE ATENCIÓN DE LA SALUD HUMANA Y DE ASISTENCIA SOCIAL"),
        ("artisticas_entretenimiento_recreativas", "ACTIVIDADES ARTÍSTICAS, DE ENTRETENIMIENTO Y RECREATIVAS"),
        ("otras_actividades_servicios", "OTRAS ACTIVIDADES DE SERVICIOS"),
        ("hogares_empleadores_no_diferenciadas", "ACTIVIDADES DE LOS HOGARES COMO EMPLEADORES; ACTIVIDADES NO DIFERENCIADAS DE LOS HOGARES"),
        ("organizaciones_extraterritoriales", "ACTIVIDADES DE ORGANIZACIONES Y ÓRGANOS EXTRATERRITORIALES"),
    ]
    macrosector = models.CharField(
        max_length=200,
        choices=MACROSECTOR_CHOICES,
        default="agricultura_ganaderia_silvicultura_pesca",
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
    macrosector = models.CharField(max_length=100, blank=True, null=True, verbose_name="Macrosector")
    sectorial = models.CharField(max_length=200, blank=True, null=True, verbose_name="Sectorial")
    actividades_economicas = models.JSONField(blank=True, null=True, default=list, verbose_name="Actividades económicas")
    actividad_economica_codigos = models.JSONField(blank=True, null=True, default=list, verbose_name="Códigos actividades económicas")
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


# =======================================================================================
# MODELOS PARA CARACTERIZACIÓN PRODUCTIVA
# =======================================================================================

class CaracterizacionProductiva(models.Model):
    """
    Caracterización productiva por establecimiento.
    Cada establecimiento tiene su propia caracterización productiva.
    """
    establecimiento = models.ForeignKey(
        Establecimiento,
        on_delete=models.CASCADE,
        related_name='caracterizaciones_productivas',
        verbose_name="Establecimiento",
        null=True,
        blank=True
    )
    actividad_economica = models.CharField(
        max_length=200,
        verbose_name="Actividad económica"
    )
    actividad_economica_codigo = models.CharField(
        max_length=50,
        blank=True,
        verbose_name="Código actividad económica"
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    completado = models.BooleanField(
        default=False,
        verbose_name="¿Caracterización completada?"
    )
    
    # Comercialización
    comercializacion_interna = models.BooleanField(
        default=False,
        verbose_name="Comercialización interna"
    )
    comercializacion_externa = models.BooleanField(
        default=False,
        verbose_name="Comercialización externa"
    )
    
    ALCANCE_GEOGRAFICO_CHOICES = [
        ('local', 'Local/Regional'),
        ('nacional', 'Nacional'),
        ('internacional', 'Internacional'),
    ]
    alcance_geografico = models.CharField(
        max_length=20,
        choices=ALCANCE_GEOGRAFICO_CHOICES,
        blank=True,
        verbose_name="Alcance geográfico"
    )
    
    # Regiones de comercialización (si es nacional)
    regiones_comercializacion = models.JSONField(
        blank=True,
        null=True,
        default=list,
        verbose_name="Regiones de comercialización"
    )
    
    class Meta:
        verbose_name = "Caracterización Productiva"
        verbose_name_plural = "Caracterizaciones Productivas"
        ordering = ['-fecha_actualizacion']
        unique_together = ['establecimiento', 'actividad_economica']
    
    def __str__(self):
        return f"{self.establecimiento.nombre_establecimiento} - {self.actividad_economica}"


class EspecieProducida(models.Model):
    """
    Especies/tipos producidos dentro de una caracterización productiva.
    """
    caracterizacion = models.ForeignKey(
        CaracterizacionProductiva,
        on_delete=models.CASCADE,
        related_name='especies_producidas',
        verbose_name="Caracterización productiva"
    )
    nombre_especie = models.CharField(
        max_length=200,
        verbose_name="Nombre de la especie/tipo"
    )
    es_otro = models.BooleanField(
        default=False,
        verbose_name="¿Es 'Otro'?"
    )
    descripcion_otro = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Descripción si es 'Otro'"
    )
    
    # Cantidad producida
    cantidad = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Cantidad producida"
    )
    
    UNIDAD_CHOICES = [
        ('kg_año', 'kg/año'),
        ('ton_año', 'toneladas/año'),
        ('kg_temporada', 'kg/temporada'),
        ('ton_temporada', 'toneladas/temporada'),
        ('unidades_año', 'unidades/año'),
        ('litros_año', 'litros/año'),
    ]
    unidad = models.CharField(
        max_length=20,
        choices=UNIDAD_CHOICES,
        default='kg_año',
        verbose_name="Unidad de medida"
    )
    
    class Meta:
        verbose_name = "Especie Producida"
        verbose_name_plural = "Especies Producidas"
        ordering = ['nombre_especie']
    
    def __str__(self):
        if self.es_otro:
            return f"{self.descripcion_otro} (Otro)"
        return self.nombre_especie


class TemporalidadProductiva(models.Model):
    """
    Matriz de labores × meses.
    Registra qué labores se realizan en qué meses del año.
    """
    caracterizacion = models.ForeignKey(
        CaracterizacionProductiva,
        on_delete=models.CASCADE,
        related_name='temporalidades',
        verbose_name="Caracterización productiva"
    )
    labor = models.CharField(
        max_length=200,
        verbose_name="Labor/Actividad productiva"
    )
    labor_codigo = models.CharField(
        max_length=50,
        blank=True,
        verbose_name="Código de labor"
    )
    
    # Meses (1=enero, 12=diciembre)
    enero = models.BooleanField(default=False)
    febrero = models.BooleanField(default=False)
    marzo = models.BooleanField(default=False)
    abril = models.BooleanField(default=False)
    mayo = models.BooleanField(default=False)
    junio = models.BooleanField(default=False)
    julio = models.BooleanField(default=False)
    agosto = models.BooleanField(default=False)
    septiembre = models.BooleanField(default=False)
    octubre = models.BooleanField(default=False)
    noviembre = models.BooleanField(default=False)
    diciembre = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Temporalidad Productiva"
        verbose_name_plural = "Temporalidades Productivas"
        unique_together = ['caracterizacion', 'labor_codigo']
    
    def __str__(self):
        return f"{self.caracterizacion.actividad_economica} - {self.labor}"
    
    def tiene_meses_activos(self):
        """Verifica si al menos un mes está marcado"""
        return any([
            self.enero, self.febrero, self.marzo, self.abril,
            self.mayo, self.junio, self.julio, self.agosto,
            self.septiembre, self.octubre, self.noviembre, self.diciembre
        ])
    
    def meses_activos(self):
        """Retorna lista de números de meses activos (1-12)"""
        meses = []
        if self.enero: meses.append(1)
        if self.febrero: meses.append(2)
        if self.marzo: meses.append(3)
        if self.abril: meses.append(4)
        if self.mayo: meses.append(5)
        if self.junio: meses.append(6)
        if self.julio: meses.append(7)
        if self.agosto: meses.append(8)
        if self.septiembre: meses.append(9)
        if self.octubre: meses.append(10)
        if self.noviembre: meses.append(11)
        if self.diciembre: meses.append(12)
        return meses


class ResiduoDerivado(models.Model):
    """
    Residuos derivados automáticamente de las labores productivas.
    La empresa solo confirma o descarta.
    """
    caracterizacion = models.ForeignKey(
        CaracterizacionProductiva,
        on_delete=models.CASCADE,
        related_name='residuos_derivados',
        verbose_name="Caracterización productiva"
    )
    tipo_residuo = models.CharField(
        max_length=200,
        verbose_name="Tipo de residuo"
    )
    residuo_codigo = models.CharField(
        max_length=50,
        blank=True,
        verbose_name="Código de residuo"
    )
    descripcion = models.TextField(
        blank=True,
        verbose_name="Descripción del residuo"
    )
    
    # Confirmación de generación
    ESTADO_CHOICES = [
        ('propuesto', 'Propuesto por el sistema'),
        ('confirmado', 'Confirmado por la empresa'),
        ('descartado', 'Descartado por la empresa'),
    ]
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='propuesto',
        verbose_name="Estado"
    )
    
    # Relación con las labores que lo generan
    labores_asociadas = models.JSONField(
        blank=True,
        null=True,
        default=list,
        verbose_name="Labores que generan este residuo"
    )
    
    class Meta:
        verbose_name = "Residuo Derivado"
        verbose_name_plural = "Residuos Derivados"
        unique_together = ['caracterizacion', 'residuo_codigo']
    
    def __str__(self):
        return f"{self.tipo_residuo} - {self.get_estado_display()}"


class PerfilSectorial(models.Model):
    SECTORIALES = [
        ("agricultura", "Agricultura"),
        ("ganaderia", "Ganadería"),
        ("caza", "Caza"),
        ("silvicultura", "Silvicultura"),
        ("pesca", "Pesca"),
        ("acuicultura", "Acuicultura"),
    ]

    establecimiento = models.OneToOneField(
        "Establecimiento",
        on_delete=models.CASCADE,
        related_name="perfil_sectorial"
    )

    sectorial = models.CharField(
        max_length=50,
        choices=SECTORIALES
    )

    data = models.JSONField(
        default=dict,
        blank=True
    )

    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Perfil Sectorial"
        verbose_name_plural = "Perfiles Sectoriales"

    def __str__(self):
        return f"PerfilSectorial - {self.establecimiento} ({self.sectorial})"
