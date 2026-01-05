from django.urls import path
from . import views

app_name = 'diagnostico'

urlpatterns = [
	# Diagnóstico principal
	path('diagnostico/', views.diagnostico, name='diagnostico'),
	path('diagnostico/iniciar/', views.iniciar_diagnostico, name='iniciar_diagnostico'),
	path('diagnostico/iniciar/<int:establecimiento_id>/', views.iniciar_diagnostico, name='iniciar_diagnostico'),

	# Flujo de dimensiones y preguntas
	path('diagnostico/<int:cuestionario_id>/pregunta/<int:pregunta_id>/', views.responder_pregunta, name='responder_pregunta'),
	path('diagnostico/<int:cuestionario_id>/resumen/', views.resumen_diagnostico, name='resumen_diagnostico'),
	path('diagnostico/<int:cuestionario_id>/eliminar/', views.eliminar_cuestionario, name='eliminar_cuestionario'),

	# CRUD de dimensiones
	path('dimensiones/', views.lista_dimensiones, name='lista_dimensiones'),
	path('dimensiones/crear/', views.crear_dimension, name='crear_dimension'),
	path('dimensiones/<int:pk>/', views.detalle_dimension, name='detalle_dimension'),
	path('dimensiones/<int:pk>/editar/', views.editar_dimension, name='editar_dimension'),
	path('dimensiones/<int:pk>/eliminar/', views.eliminar_dimension, name='eliminar_dimension'),

    # Histórico por establecimiento
	path('historico/', views.historial_establecimiento, name='historico_establecimiento'),
	path('historico/', views.historial_establecimiento, name='historico'),  # Alias
]

