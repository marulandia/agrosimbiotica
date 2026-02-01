from django.urls import path
from . import views

app_name = 'marketplace'

urlpatterns = [
    path('', views.marketplace_publica, name='marketplace_publica'),
    # Ofertas de residuo
    path('ofertas/', views.lista_ofertas, name='lista_ofertas'),
    path('ofertas/crear/', views.crear_oferta, name='crear_oferta'),
    path('ofertas/<int:pk>/', views.detalle_oferta, name='detalle_oferta'),
    path('ofertas/<int:pk>/editar/', views.editar_oferta, name='editar_oferta'),
    path('ofertas/<int:pk>/eliminar/', views.eliminar_oferta, name='eliminar_oferta'),

    # Demandas de residuo
    path('demandas/', views.lista_demandas, name='lista_demandas'),
    path('demandas/crear/', views.crear_demanda, name='crear_demanda'),
    path('demandas/<int:pk>/', views.detalle_demanda, name='detalle_demanda'),
    path('demandas/<int:pk>/editar/', views.editar_demanda, name='editar_demanda'),
    path('demandas/<int:pk>/eliminar/', views.eliminar_demanda, name='eliminar_demanda'),
]
