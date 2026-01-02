from django.db import models
from django.contrib.auth.models import User

class EmpresaProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='empresa_profile')
    nombre = models.CharField(max_length=150)  # nombre del representante/contacto
    apellido = models.CharField(max_length=150)  # apellido del representante/contacto
    empresa = models.CharField(max_length=200)  # razón social o nombre comercial
    rol = models.CharField(max_length=100, blank=True, null=True)  # rol principal
    rol_otro = models.CharField(max_length=100, blank=True, null=True)  # especificar si rol=Otro
    macrosector = models.CharField(max_length=100)  # sector económico
    correo = models.EmailField()  # email de contacto
    region = models.CharField(max_length=100)  # ubicación territorial
    provincia = models.CharField(max_length=100)  # ubicación territorial
    comuna = models.CharField(max_length=100)  # ubicación territorial
    calle_numero = models.CharField(max_length=255)  # dirección física
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.empresa

class Establecimiento(models.Model):
    empresa = models.ForeignKey(EmpresaProfile, on_delete=models.CASCADE, related_name='establecimientos')
    nombre_establecimiento = models.CharField(max_length=200)
    direccion = models.CharField(max_length=255)
    comuna = models.CharField(max_length=100, blank=True)
    region = models.CharField(max_length=100, blank=True)
    provincia = models.CharField(max_length=100, blank=True)
    tipo_establecimiento = models.CharField(max_length=100, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre_establecimiento} ({self.empresa.empresa})"
