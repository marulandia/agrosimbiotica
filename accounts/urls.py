from django.urls import path
from .views import campania_agricola_wizard
urlpatterns = []
urlpatterns += [
    path('campania-agricola/wizard/', campania_agricola_wizard, name='campania_agricola_wizard'),
]
# URLs genéricas para perfiles estructurales de cualquier macrosector
from .views import PerfilEstructuralCreateView, PerfilEstructuralDetailView

urlpatterns += [
    path('perfil/<str:perfil>/<int:establecimiento_id>/crear/', PerfilEstructuralCreateView.as_view(), name='perfil_estructural_create'),
    path('perfil/<str:perfil>/<int:establecimiento_id>/', PerfilEstructuralDetailView.as_view(), name='perfil_estructural_detail'),
]
from . import views
from .views import PerfilAgricolaCreateView, PerfilAgricolaDetailView

# Perfiles estructurales Macrosector A
urlpatterns += [
    path('perfil-agricola/<int:establecimiento_id>/crear/', PerfilAgricolaCreateView.as_view(), name='perfil_agricola_create'),
    path('perfil-agricola/<int:establecimiento_id>/', PerfilAgricolaDetailView.as_view(), name='perfil_agricola_detail'),
    path('establecimiento/<int:establecimiento_id>/perfil/<str:perfil>/', views.perfil_estructural_view, name='perfil_estructural'),
    path('establecimiento/<int:establecimiento_id>/perfil/<str:perfil>/editar/', views.perfil_estructural_edit, name='perfil_estructural_edit'),
    path('establecimiento/<int:establecimiento_id>/perfil/<str:perfil>/eliminar/', views.perfil_estructural_delete, name='perfil_estructural_delete'),
]

# Producción anual
urlpatterns += [
    path('establecimiento/<int:establecimiento_id>/produccion/', views.produccion_anual_list, name='produccion_anual_list'),
    path('establecimiento/<int:establecimiento_id>/produccion/nuevo/', views.produccion_anual_create, name='produccion_anual_create'),
    path('establecimiento/<int:establecimiento_id>/produccion/<int:pk>/editar/', views.produccion_anual_edit, name='produccion_anual_edit'),
    path('establecimiento/<int:establecimiento_id>/produccion/<int:pk>/eliminar/', views.produccion_anual_delete, name='produccion_anual_delete'),
]
from django.urls import path
from . import views
from . import views_caracterizacion

app_name = 'usuarios'

urlpatterns = [
    path('usuario/perfil/', views.perfil_usuario, name='perfil_usuario'),
    path('usuario/<int:pk>/editar/', views.editar_usuario, name='editar_usuario'),
    path('usuario/<int:pk>/eliminar/', views.eliminar_usuario, name='eliminar_usuario'),
    path('usuario/cambiar-password/', views.cambiar_password, name='cambiar_password'),
    path('empresa/pregunta-inscribir/', views.pregunta_inscribir_empresa, name='pregunta_inscribir_empresa'),
    path('login/', views.login_usuario, name='login'),
    path('logout/', views.logout_usuario, name='logout'),
    path('registro/', views.crear_usuario, name='crear_usuario'),
    path('empresa/crear/', views.crear_empresa, name='crear_empresa'),
    path('empresa/<int:pk>/', views.perfil_empresa, name='perfil_empresa'),
    path('empresa/<int:pk>/editar/', views.editar_empresa, name='editar_empresa'),
    path('empresa/<int:pk>/eliminar/', views.eliminar_empresa, name='eliminar_empresa'),
    path('empresa/<int:empresa_pk>/establecimiento/crear/', views.crear_establecimiento, name='crear_establecimiento'),
    path('establecimiento/<int:establecimiento_id>/editar/', views.editar_establecimiento, name='editar_establecimiento'),
    path('establecimiento/<int:establecimiento_id>/eliminar/', views.eliminar_establecimiento, name='eliminar_establecimiento'),
    path('establecimiento/<int:establecimiento_id>/', views.detalle_establecimiento, name='detalle_establecimiento'),
    path('empresas/', views.lista_empresas, name='lista_empresas'),
    path('establecimientos/', views.lista_establecimientos, name='lista_establecimientos'),
    
    # Caracterización productiva (por establecimiento)
    path('establecimiento/<int:establecimiento_pk>/caracterizacion/', views_caracterizacion.caracterizacion_productiva, name='caracterizacion_productiva'),
    path('establecimiento/<int:establecimiento_pk>/caracterizacion/iniciar/', views_caracterizacion.iniciar_caracterizacion, name='iniciar_caracterizacion'),
    path('caracterizacion/<int:caracterizacion_pk>/especies/', views_caracterizacion.caracterizacion_especies, name='caracterizacion_especies'),
    path('caracterizacion/<int:caracterizacion_pk>/temporalidad/', views_caracterizacion.caracterizacion_temporalidad, name='caracterizacion_temporalidad'),
    path('caracterizacion/<int:caracterizacion_pk>/residuos/', views_caracterizacion.caracterizacion_residuos, name='caracterizacion_residuos'),
    path('caracterizacion/<int:caracterizacion_pk>/comercializacion/', views_caracterizacion.caracterizacion_comercializacion, name='caracterizacion_comercializacion'),
    path('caracterizacion/<int:caracterizacion_pk>/eliminar/', views_caracterizacion.eliminar_caracterizacion, name='eliminar_caracterizacion'),
]
