from django.db import models
from accounts.models import EmpresaProfile, Establecimiento

class OfertaResiduo(models.Model):
	empresa = models.ForeignKey(EmpresaProfile, on_delete=models.CASCADE, related_name='ofertas_residuo')
	establecimiento = models.ForeignKey(Establecimiento, on_delete=models.CASCADE, related_name='ofertas_residuo')
	tipo = models.CharField(max_length=100)
	SUBTIPO_CHOICES = [
		("subtipo1", "Subtipo 1"),
		("subtipo2", "Subtipo 2"),
		("subtipo3", "Subtipo 3"),
	]
	subtipo = models.CharField(max_length=100, choices=SUBTIPO_CHOICES, blank=True)
	descripcion = models.TextField(blank=True)
	cantidad = models.FloatField()
	UNIDAD_CHOICES = [
		("kg", "kg"),
		("ton", "ton"),
		("unidades", "unidades"),
		("m3", "m3"),
		("L", "L"),
	]
	unidad = models.CharField(max_length=20, choices=UNIDAD_CHOICES)
	estado_fisico = models.CharField(max_length=50)
	restricciones = models.TextField(blank=True)
	observaciones = models.TextField(blank=True)
	fecha_publicacion = models.DateTimeField(auto_now_add=True)
	disponible = models.BooleanField(default=True)

	def __str__(self):
		return f"Oferta de {self.tipo} ({self.cantidad} {self.unidad}) - {self.empresa.empresa}"

class DemandaResiduo(models.Model):
	empresa = models.ForeignKey(EmpresaProfile, on_delete=models.CASCADE, related_name='demandas_residuo')
	establecimiento = models.ForeignKey(Establecimiento, on_delete=models.CASCADE, related_name='demandas_residuo')
	tipo = models.CharField(max_length=100)
	SUBTIPO_CHOICES = [
		("subtipo1", "Subtipo 1"),
		("subtipo2", "Subtipo 2"),
		("subtipo3", "Subtipo 3"),
	]
	subtipo = models.CharField(max_length=100, choices=SUBTIPO_CHOICES, blank=True)
	descripcion = models.TextField(blank=True)
	requerimientos = models.TextField(blank=True)
	cantidad_minima = models.FloatField()
	UNIDAD_CHOICES = [
		("kg", "kg"),
		("ton", "ton"),
		("unidades", "unidades"),
		("m3", "m3"),
		("L", "L"),
	]
	unidad = models.CharField(max_length=20, choices=UNIDAD_CHOICES)
	observaciones = models.TextField(blank=True)
	fecha_publicacion = models.DateTimeField(auto_now_add=True)
	activa = models.BooleanField(default=True)

	def __str__(self):
		return f"Demanda de {self.tipo} ({self.cantidad_minima} {self.unidad}) - {self.empresa.empresa}"
