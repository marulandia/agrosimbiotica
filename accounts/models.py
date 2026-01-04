from django.db import models
from django.contrib.auth.models import User

class EmpresaProfile(models.Model):
    actividad_economica_codigo = models.CharField(max_length=20, blank=True, null=True, verbose_name="Código actividad económica")
    sectorial = models.CharField(max_length=200, blank=True, null=True, verbose_name="Sectorial")
    actividad_economica = models.CharField(max_length=200, blank=True, null=True, verbose_name="Actividad económica")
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
