
from django.db import models
from accounts.models import EmpresaProfile, Establecimiento

class Dimension(models.Model):
	nombre = models.CharField(max_length=100)
	descripcion = models.TextField(blank=True)
	orden = models.IntegerField(default=0, help_text="Orden de presentación de la dimensión")
	
	class Meta:
		ordering = ['orden', 'id']
	
	def __str__(self):
		return self.nombre

class Pregunta(models.Model):
	dimension = models.ForeignKey(Dimension, on_delete=models.CASCADE)
	texto = models.CharField(max_length=255)
	tipo = models.CharField(max_length=20, choices=[('texto','Texto'),('opcion','Opción múltiple')], default='texto')
	orden = models.IntegerField(default=0, help_text="Orden de la pregunta dentro de su dimensión")
	
	class Meta:
		ordering = ['dimension__orden', 'orden', 'id']
	
	def __str__(self):
		return self.texto

class OpcionPregunta(models.Model):
	pregunta = models.ForeignKey(Pregunta, on_delete=models.CASCADE)
	texto = models.CharField(max_length=255)
	valor = models.IntegerField(default=0)
	def __str__(self):
		return f"{self.pregunta.texto} - {self.texto}"

class Cuestionario(models.Model):
	establecimiento = models.ForeignKey(Establecimiento, on_delete=models.CASCADE)
	fecha_inicio = models.DateTimeField(auto_now_add=True)
	fecha_fin = models.DateTimeField(null=True, blank=True)
	completado = models.BooleanField(default=False)
	def __str__(self):
		return f"Cuestionario {self.id} - {self.establecimiento.nombre_establecimiento}"

class Respuesta(models.Model):
	cuestionario = models.ForeignKey(Cuestionario, on_delete=models.CASCADE)
	pregunta = models.ForeignKey(Pregunta, on_delete=models.CASCADE)
	texto_respuesta = models.TextField(blank=True)
	opcion = models.ForeignKey(OpcionPregunta, null=True, blank=True, on_delete=models.SET_NULL)
	def __str__(self):
		return f"{self.cuestionario} - {self.pregunta}"

class ResultadoDimension(models.Model):
	cuestionario = models.ForeignKey(Cuestionario, on_delete=models.CASCADE)
	dimension = models.ForeignKey(Dimension, on_delete=models.CASCADE)
	puntaje = models.FloatField()
	def __str__(self):
		return f"{self.cuestionario} - {self.dimension}"

class ResultadoGeneral(models.Model):
	cuestionario = models.OneToOneField(Cuestionario, on_delete=models.CASCADE)
	puntaje_total = models.FloatField()
	def __str__(self):
		return f"{self.cuestionario} - Total"

class Reporte(models.Model):
	cuestionario = models.ForeignKey(Cuestionario, on_delete=models.CASCADE)
	archivo = models.FileField(upload_to='reportes/')
	fecha_generacion = models.DateTimeField(auto_now_add=True)
	def __str__(self):
		return f"Reporte {self.id} - {self.cuestionario}"

class AnalisisBenchmark(models.Model):
	empresa = models.ForeignKey(EmpresaProfile, on_delete=models.CASCADE)
	descripcion = models.TextField()
	fecha = models.DateField(auto_now_add=True)
	def __str__(self):
		return f"Benchmark {self.empresa.nombre} - {self.fecha}"

class SesionDiagnostico(models.Model):
	empresa = models.ForeignKey(EmpresaProfile, on_delete=models.CASCADE)
	fecha_inicio = models.DateTimeField(auto_now_add=True)
	fecha_fin = models.DateTimeField(null=True, blank=True)
	estado = models.CharField(max_length=20, default='activa')
	def __str__(self):
		return f"Sesion {self.id} - {self.empresa.nombre}"

class EventoActividad(models.Model):
	sesion = models.ForeignKey(SesionDiagnostico, on_delete=models.CASCADE)
	descripcion = models.TextField()
	fecha = models.DateTimeField(auto_now_add=True)
	def __str__(self):
		return f"Evento {self.id} - {self.sesion}"

class Recomendacion(models.Model):
	dimension = models.ForeignKey(Dimension, on_delete=models.CASCADE)
	texto = models.TextField()
	def __str__(self):
		return f"{self.dimension} - {self.texto[:30]}..."

class RecomendacionPersonalizada(models.Model):
	resultado_dimension = models.ForeignKey(ResultadoDimension, on_delete=models.CASCADE)
	recomendacion = models.ForeignKey(Recomendacion, on_delete=models.CASCADE)
	def __str__(self):
		return f"{self.resultado_dimension} - {self.recomendacion}"

class ConfiguracionDiagnostico(models.Model):
	parametro = models.CharField(max_length=100, unique=True)
	valor = models.CharField(max_length=255)
	def __str__(self):
		return f"{self.parametro}: {self.valor}"
