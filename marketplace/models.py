from django.db import models
from accounts.models import EmpresaProfile, Establecimiento

class OfertaResiduo(models.Model):
	empresa = models.ForeignKey(EmpresaProfile, on_delete=models.CASCADE, related_name='ofertas_residuo')
	establecimiento = models.ForeignKey(Establecimiento, on_delete=models.CASCADE, related_name='ofertas_residuo')
	tipo = models.CharField(max_length=100)
	cantidad = models.FloatField()
	unidad = models.CharField(max_length=20)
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
	requerimientos = models.TextField(blank=True)
	cantidad_minima = models.FloatField()
	unidad = models.CharField(max_length=20)
	observaciones = models.TextField(blank=True)
	fecha_publicacion = models.DateTimeField(auto_now_add=True)
	activa = models.BooleanField(default=True)

	def __str__(self):
		return f"Demanda de {self.tipo} ({self.cantidad_minima} {self.unidad}) - {self.empresa.empresa}"
