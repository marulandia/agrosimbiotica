import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'asb_diagnostico.settings')
django.setup()

from diagnostico.models import Cuestionario, Respuesta, Dimension

# Obtener todos los cuestionarios
cuests = Cuestionario.objects.all().order_by('-id')
print(f'Total cuestionarios: {cuests.count()}')

for cuest in cuests[:3]:  # Solo los 3 más recientes
    print(f'\n=== Cuestionario ID: {cuest.id} ===')
    print(f'Establecimiento: {cuest.establecimiento.nombre_establecimiento}')
    print(f'Completado: {cuest.completado}')
    print(f'Total respuestas: {Respuesta.objects.filter(cuestionario=cuest).count()}')
    
    print('\nRespuestas por dimensión:')
    for dim in Dimension.objects.all().order_by('orden'):
        resp = Respuesta.objects.filter(cuestionario=cuest, pregunta__dimension=dim)
        if resp.exists():
            sies = sum(1 for r in resp if r.texto_respuesta == '1')
            print(f'  {dim.nombre}: {resp.count()} respuestas, {sies} Sí')

