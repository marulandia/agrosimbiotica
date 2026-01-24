from django.contrib.auth.decorators import login_required, permission_required, user_passes_test
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseRedirect
from django.urls import reverse
from accounts.models import Establecimiento

from django.contrib import messages
from django.utils import timezone
from accounts.models import Establecimiento
from .models import Dimension, Pregunta, OpcionPregunta, Cuestionario, Respuesta, ResultadoDimension
from .forms import CuestionarioForm, RespuestaForm, DimensionForm
from .models import Cuestionario


# Vista de histórico de diagnósticos por establecimiento
@login_required
def historial_establecimiento(request):
	establecimientos = Establecimiento.objects.filter(empresa__user=request.user)
	establecimiento_id = request.GET.get('establecimiento')
	diagnosticos = []
	establecimiento_seleccionado = None
	
	if establecimiento_id:
		establecimiento_seleccionado = get_object_or_404(establecimientos, id=establecimiento_id)
		# Mostrar diagnósticos de TODA la empresa, no solo del establecimiento seleccionado
		diagnosticos = Cuestionario.objects.filter(establecimiento__empresa=establecimiento_seleccionado.empresa).order_by('-fecha_inicio')
	else:
		# Si no hay establecimiento seleccionado, tomar el primero automáticamente
		if establecimientos.exists():
			establecimiento_seleccionado = establecimientos.first()
			diagnosticos = Cuestionario.objects.filter(establecimiento__empresa=establecimiento_seleccionado.empresa).order_by('-fecha_inicio')
	
	context = {
		'establecimientos': establecimientos,
		'establecimiento_seleccionado': establecimiento_seleccionado,
		'diagnosticos': diagnosticos,
	}
	return render(request, 'historico.html', context)



# 1. diagnostico (landing del módulo)
def diagnostico(request):
	return render(request, 'diagnostico/diagnostico.html')


# 3. responder_pregunta (flujo por pregunta, obligatorio)
@login_required
def responder_pregunta(request, cuestionario_id, pregunta_id):
	cuestionario = get_object_or_404(Cuestionario, id=cuestionario_id)
	pregunta = get_object_or_404(Pregunta, id=pregunta_id)
	respuesta = Respuesta.objects.filter(cuestionario=cuestionario, pregunta=pregunta).first()
	opciones = OpcionPregunta.objects.filter(pregunta=pregunta)
	if request.method == 'POST':
		form = RespuestaForm(request.POST, instance=respuesta)
		if form.is_valid():
			nueva_respuesta = form.save(commit=False)
			nueva_respuesta.cuestionario = cuestionario
			nueva_respuesta.pregunta = pregunta
			nueva_respuesta.save()
			# Buscar siguiente pregunta global (no solo en la dimensión)
			preguntas = Pregunta.objects.order_by('dimension__id', 'id')
			idx = list(preguntas).index(pregunta)
			if idx + 1 < preguntas.count():
				siguiente_pregunta = preguntas[idx + 1]
				return redirect('diagnostico:responder_pregunta', cuestionario_id=cuestionario.id, pregunta_id=siguiente_pregunta.id)
			else:
				return redirect('diagnostico:resumen_diagnostico', cuestionario_id=cuestionario.id)
	else:
		form = RespuestaForm(instance=respuesta)
	total_preguntas = Pregunta.objects.count()
	orden = list(Pregunta.objects.order_by('dimension__id', 'id')).index(pregunta) + 1
	return render(request, 'diagnostico/responder_pregunta.html', {
		'cuestionario': cuestionario,
		'pregunta': pregunta,
		'opciones': opciones,
		'form': form,
		'respuesta': respuesta,
		'orden': orden,
		'total_preguntas': total_preguntas,
	})

# 5. resumen_diagnostico
@login_required
def resumen_diagnostico(request, cuestionario_id):
	cuestionario = get_object_or_404(Cuestionario, id=cuestionario_id)
	respuestas = Respuesta.objects.filter(cuestionario=cuestionario).select_related('pregunta__dimension')
	# Calcular puntaje por dimensión
	puntaje_dimensiones = {}
	for dim in Dimension.objects.all():
		puntaje_dimensiones[dim.nombre] = sum(
			getattr(r, 'valor', 0) for r in respuestas if r.pregunta.dimension == dim
		)
	puntaje_total = sum(getattr(r, 'valor', 0) for r in respuestas)
	# Nivel de madurez ejemplo
	if puntaje_total < 10:
		nivel_madurez = 'Incipiente'
	elif puntaje_total < 20:
		nivel_madurez = 'Intermedio'
	else:
		nivel_madurez = 'Avanzado'
	return render(request, 'diagnostico/resumen_diagnostico.html', {
		'cuestionario': cuestionario,
		'respuestas': respuestas,
		'puntaje_dimensiones': puntaje_dimensiones,
		'puntaje_total': puntaje_total,
		'nivel_madurez': nivel_madurez,
	})

# 6. lista_dimensiones
def es_admin(user):
	return user.is_superuser or user.has_perm('diagnostico.view_dimension')

@user_passes_test(es_admin, login_url=None)
def lista_dimensiones(request):
	dimensiones = Dimension.objects.all()
	return render(request, 'diagnostico/lista_dimensiones.html', {'dimensiones': dimensiones})

# 7. detalle_dimension
def detalle_dimension(request, pk):
	dimension = get_object_or_404(Dimension, pk=pk)
	preguntas = Pregunta.objects.filter(dimension=dimension)
	return render(request, 'diagnostico/detalle_dimension.html', {
		'dimension': dimension,
		'preguntas': preguntas,
	})

# 8. crear_dimension
@login_required
@permission_required('diagnostico.add_dimension', raise_exception=True)
def crear_dimension(request):
	if request.method == 'POST':
		form = DimensionForm(request.POST)
		if form.is_valid():
			form.save()
			messages.success(request, 'Dimensión creada correctamente.')
			return redirect('diagnostico:lista_dimensiones')
	else:
		form = DimensionForm()
	return render(request, 'diagnostico/crear_dimension.html', {'form': form})

# 9. editar_dimension
@login_required
@permission_required('diagnostico.change_dimension', raise_exception=True)
def editar_dimension(request, pk):
	dimension = get_object_or_404(Dimension, pk=pk)
	if request.method == 'POST':
		form = DimensionForm(request.POST, instance=dimension)
		if form.is_valid():
			form.save()
			messages.success(request, 'Dimensión actualizada correctamente.')
			return redirect('diagnostico:lista_dimensiones')
	else:
		form = DimensionForm(instance=dimension)
	return render(request, 'diagnostico/editar_dimension.html', {'form': form, 'dimension': dimension})

# 10. eliminar_dimension
@login_required
@permission_required('diagnostico.delete_dimension', raise_exception=True)
def eliminar_dimension(request, pk):
	dimension = get_object_or_404(Dimension, pk=pk)
	if request.method == 'POST':
		dimension.delete()
		messages.success(request, 'Dimensión eliminada correctamente.')
		return redirect('diagnostico:lista_dimensiones')
	return render(request, 'diagnostico/eliminar_dimension.html', {'dimension': dimension})

# 1. diagnostico (landing del módulo)
def diagnostico(request):
	return render(request, 'diagnostico/diagnostico.html')

# 2. iniciar_diagnostico
@login_required(login_url='usuarios:login')
def iniciar_diagnostico(request, establecimiento_id=None):
	from accounts.models import EmpresaProfile
	# Obtener establecimientos del usuario (a través de todas sus empresas)
	establecimientos = Establecimiento.objects.filter(empresa__user=request.user).select_related('empresa')
	# Obtener la primera empresa del usuario (para crear establecimiento)
	empresa_pk = None
	empresas_usuario = request.user.empresa_profiles.all()
	if empresas_usuario.exists():
		empresa_pk = empresas_usuario.first().pk
	
	# Si se proporciona establecimiento_id en la URL, pre-seleccionar ese establecimiento
	establecimiento_preseleccionado = None
	if establecimiento_id:
		establecimiento_preseleccionado = establecimientos.filter(id=establecimiento_id).first()
		# Si el establecimiento existe, crear el diagnóstico directamente
		if establecimiento_preseleccionado:
			cuestionario = Cuestionario.objects.create(
				establecimiento=establecimiento_preseleccionado,
				fecha_inicio=timezone.now()
			)
			
			# Buscar la primera pregunta
			primera_pregunta = Pregunta.objects.order_by('dimension__orden', 'orden', 'id').first()
			if primera_pregunta:
				return redirect('diagnostico:responder_pregunta', cuestionario_id=cuestionario.id, pregunta_id=primera_pregunta.id)
			else:
				messages.error(request, "No hay preguntas disponibles en el sistema.")
				return redirect('usuarios:perfil_usuario')
	
	mensaje_error = None
	if request.method == 'POST':
		establecimiento_id = request.POST.get('establecimiento_id')
		est_obj = establecimientos.filter(id=establecimiento_id).first() if establecimiento_id else None
		
		if est_obj:
			# Crear el cuestionario directamente
			cuestionario = Cuestionario.objects.create(
				establecimiento=est_obj,
				fecha_inicio=timezone.now()
			)
			
			# Buscar la primera pregunta
			primera_pregunta = Pregunta.objects.order_by('dimension__orden', 'orden', 'id').first()
			if primera_pregunta:
				return redirect('diagnostico:responder_pregunta', cuestionario_id=cuestionario.id, pregunta_id=primera_pregunta.id)
			else:
				mensaje_error = "No hay preguntas disponibles en el sistema."
		else:
			mensaje_error = "Debes seleccionar un establecimiento válido para el diagnóstico."
	
	form = CuestionarioForm()
	return render(request, 'diagnostico/iniciar_diagnostico.html', {
		'form': form,
		'establecimientos': establecimientos,
		'establecimiento_preseleccionado': establecimiento_preseleccionado,
		'mensaje': mensaje_error,
		'mostrar_registro': False,
		'empresa_pk': empresa_pk
	})



# 3. responder_pregunta (flujo por dimensión con todas sus preguntas)
@login_required
def responder_pregunta(request, cuestionario_id, pregunta_id):
	cuestionario = get_object_or_404(Cuestionario, id=cuestionario_id)
	
	# Obtener la pregunta correcta para continuar (solo en GET y si pregunta_id == 1)
	if request.method == 'GET' and pregunta_id == 1:
		# Solo detectar automáticamente si viene del botón "Continuar" del histórico
		pregunta = None
		respuestas_existentes_cuest = Respuesta.objects.filter(cuestionario=cuestionario)
		
		if respuestas_existentes_cuest.exists():
			# Recorrer TODAS las dimensiones en orden para encontrar la primera con preguntas sin responder
			todas_dimensiones = Dimension.objects.all().order_by('orden', 'id')
			for dim in todas_dimensiones:
				preguntas_dim = Pregunta.objects.filter(dimension=dim).order_by('orden', 'id')
				respuestas_dim = respuestas_existentes_cuest.filter(pregunta__dimension=dim)
				
				# Si esta dimensión tiene preguntas sin responder, continuar aquí
				if respuestas_dim.count() < preguntas_dim.count():
					pregunta = preguntas_dim.first()
					break
			
			# Si todas las dimensiones están completas, ir a resumen
			if not pregunta:
				return redirect('diagnostico:resumen_diagnostico', cuestionario_id=cuestionario.id)
		else:
			# No hay respuestas, empezar desde la primera dimensión
			primera_dimension = Dimension.objects.order_by('orden', 'id').first()
			pregunta = Pregunta.objects.filter(dimension=primera_dimension).order_by('orden', 'id').first()
		
		if not pregunta:
			return redirect('diagnostico:resumen_diagnostico', cuestionario_id=cuestionario.id)
	else:
		# En GET con pregunta_id específico o en POST, usar la pregunta del parámetro
		pregunta = get_object_or_404(Pregunta, id=pregunta_id)
	
	# Obtener la dimensión actual y todas sus preguntas
	dimension = pregunta.dimension
	preguntas_dimension = Pregunta.objects.filter(dimension=dimension).order_by('orden', 'id')
	
	if request.method == 'POST':
		# En POST, determinar la dimensión correcta desde las preguntas respondidas
		# Obtener el ID de la primera pregunta respondida para determinar la dimensión
		primera_pregunta_id = None
		for key in request.POST.keys():
			if key.startswith('pregunta_'):
				primera_pregunta_id = int(key.replace('pregunta_', ''))
				break
		
		if primera_pregunta_id:
			primera_pregunta_post = get_object_or_404(Pregunta, id=primera_pregunta_id)
			dimension = primera_pregunta_post.dimension
			preguntas_dimension = Pregunta.objects.filter(dimension=dimension).order_by('orden', 'id')
		
		# Verificar si es guardado parcial
		guardar_parcial = request.POST.get('guardar_parcial')
		
		# Validar que todas las preguntas estén respondidas (solo si no es guardado parcial)
		todas_respondidas = True
		if not guardar_parcial:
			for preg in preguntas_dimension:
				valor = request.POST.get(f'pregunta_{preg.id}')
				if not valor:
					todas_respondidas = False
					break
		
		if not todas_respondidas:
			messages.error(request, 'Debes responder todas las preguntas antes de continuar')
			# Obtener respuestas existentes para pre-seleccionar
			respuestas_existentes = {}
			for preg in preguntas_dimension:
				resp = Respuesta.objects.filter(cuestionario=cuestionario, pregunta=preg).first()
				if resp:
					respuestas_existentes[preg.id] = resp.texto_respuesta
			
			# Calcular progreso
			total_dimensiones = Dimension.objects.count()
			dimensiones_ordenadas = list(Dimension.objects.order_by('orden', 'id'))
			idx_dim = dimensiones_ordenadas.index(dimension)
			dimension_actual = idx_dim + 1
			
			# Obtener dimensión anterior para botón de retroceso
			dimension_anterior_id = None
			if idx_dim > 0:
				dimension_anterior = dimensiones_ordenadas[idx_dim - 1]
				primera_pregunta_anterior = Pregunta.objects.filter(dimension=dimension_anterior).order_by('orden', 'id').first()
				if primera_pregunta_anterior:
					dimension_anterior_id = primera_pregunta_anterior.id
			
			return render(request, 'responder_pregunta.html', {
				'cuestionario': cuestionario,
				'dimension': dimension,
				'preguntas': preguntas_dimension,
				'respuestas_existentes': respuestas_existentes,
				'dimension_actual': dimension_actual,
				'total_dimensiones': total_dimensiones,
				'dimension_anterior_id': dimension_anterior_id,
			})
		
		# Guardar respuestas de todas las preguntas de la dimensión
		for preg in preguntas_dimension:
			valor = request.POST.get(f'pregunta_{preg.id}')
			if valor:
				respuesta, created = Respuesta.objects.get_or_create(
					cuestionario=cuestionario,
					pregunta=preg,
					defaults={'texto_respuesta': valor}
				)
				if not created:
					respuesta.texto_respuesta = valor
					respuesta.save()
		
		# Si es guardado parcial, redirigir al histórico
		if guardar_parcial:
			url = reverse('diagnostico:historico_establecimiento') + '?guardado=1'
			return HttpResponseRedirect(url)
		
		# Buscar siguiente dimensión
		dimensiones = Dimension.objects.order_by('orden', 'id')
		idx_dim = list(dimensiones).index(dimension)
		if idx_dim + 1 < dimensiones.count():
			siguiente_dimension = dimensiones[idx_dim + 1]
			primera_pregunta_siguiente = Pregunta.objects.filter(dimension=siguiente_dimension).order_by('orden', 'id').first()
			if primera_pregunta_siguiente:
				return redirect('diagnostico:responder_pregunta', cuestionario_id=cuestionario.id, pregunta_id=primera_pregunta_siguiente.id)
		else:
			return redirect('diagnostico:resumen_diagnostico', cuestionario_id=cuestionario.id)
	
	# Obtener respuestas existentes para pre-seleccionar
	respuestas_existentes = {}
	for preg in preguntas_dimension:
		resp = Respuesta.objects.filter(cuestionario=cuestionario, pregunta=preg).first()
		if resp:
			respuestas_existentes[preg.id] = resp.texto_respuesta
	
	# Calcular progreso
	total_dimensiones = Dimension.objects.count()
	dimensiones_ordenadas = list(Dimension.objects.order_by('orden', 'id'))
	idx_dim = dimensiones_ordenadas.index(dimension)
	dimension_actual = idx_dim + 1
	
	# Obtener dimensión anterior para botón de retroceso
	dimension_anterior_id = None
	if idx_dim > 0:
		dimension_anterior = dimensiones_ordenadas[idx_dim - 1]
		primera_pregunta_anterior = Pregunta.objects.filter(dimension=dimension_anterior).order_by('orden', 'id').first()
		if primera_pregunta_anterior:
			dimension_anterior_id = primera_pregunta_anterior.id
	
	return render(request, 'responder_pregunta.html', {
		'cuestionario': cuestionario,
		'dimension': dimension,
		'preguntas': preguntas_dimension,
		'respuestas_existentes': respuestas_existentes,
		'dimension_actual': dimension_actual,
		'total_dimensiones': total_dimensiones,
		'dimension_anterior_id': dimension_anterior_id,
	})



# 5. resumen_diagnostico
@login_required
def resumen_diagnostico(request, cuestionario_id):
	cuestionario = get_object_or_404(Cuestionario, id=cuestionario_id)
	
	# Marcar como completado si no lo está
	if not cuestionario.completado:
		cuestionario.completado = True
		cuestionario.fecha_fin = timezone.now()
		cuestionario.save()
	
	respuestas = Respuesta.objects.filter(cuestionario=cuestionario).select_related('pregunta__dimension')
	
	# Calcular porcentaje por dimensión
	puntaje_dimensiones = {}
	for dim in Dimension.objects.all().order_by('orden'):
		respuestas_dim = [r for r in respuestas if r.pregunta.dimension == dim and r.texto_respuesta.isdigit()]
		total_preguntas = len(respuestas_dim)
		if total_preguntas > 0:
			sies = sum(int(r.texto_respuesta) for r in respuestas_dim)
			porcentaje = round((sies / total_preguntas) * 100)
			puntaje_dimensiones[dim.nombre] = {
				'porcentaje': porcentaje,
				'sies': sies,
				'total': total_preguntas
			}
	
	# Calcular porcentaje total
	total_preguntas = len([r for r in respuestas if r.texto_respuesta.isdigit()])
	if total_preguntas > 0:
		total_sies = sum(int(r.texto_respuesta) for r in respuestas if r.texto_respuesta.isdigit())
		puntaje_total = round((total_sies / total_preguntas) * 100)
	else:
		puntaje_total = 0
	
	# Nivel de madurez basado en porcentaje
	if puntaje_total < 33:
		nivel_madurez = 'Incipiente'
	elif puntaje_total < 66:
		nivel_madurez = 'Intermedio'
	else:
		nivel_madurez = 'Avanzado'
	
	return render(request, 'resumen_diagnostico.html', {
		'cuestionario': cuestionario,
		'respuestas': respuestas,
		'puntaje_dimensiones': puntaje_dimensiones,
		'puntaje_total': puntaje_total,
		'nivel_madurez': nivel_madurez,
	})

# Eliminar cuestionario
@login_required
def eliminar_cuestionario(request, cuestionario_id):
	cuestionario = get_object_or_404(Cuestionario, id=cuestionario_id)
	# Verificar que el usuario sea dueño del establecimiento
	if cuestionario.establecimiento.empresa.user != request.user:
		messages.error(request, 'No tienes permiso para eliminar este diagnóstico')
		return redirect('diagnostico:historico_establecimiento')
	
	if request.method == 'POST':
		cuestionario.delete()
		messages.success(request, 'Diagnóstico eliminado exitosamente')
		return redirect('diagnostico:historico_establecimiento')
	
	return render(request, 'confirmar_eliminar.html', {'cuestionario': cuestionario})

# 6. lista_dimensiones
def es_admin(user):
	return user.is_superuser or user.has_perm('diagnostico.view_dimension')

@user_passes_test(es_admin, login_url=None)
def lista_dimensiones(request):
	dimensiones = Dimension.objects.all()
	return render(request, 'diagnostico/lista_dimensiones.html', {'dimensiones': dimensiones})

# 7. detalle_dimension
def detalle_dimension(request, pk):
	dimension = get_object_or_404(Dimension, pk=pk)
	preguntas = Pregunta.objects.filter(dimension=dimension)
	return render(request, 'diagnostico/detalle_dimension.html', {
		'dimension': dimension,
		'preguntas': preguntas,
	})

# 8. crear_dimension
@login_required
@permission_required('diagnostico.add_dimension', raise_exception=True)
def crear_dimension(request):
	if request.method == 'POST':
		form = DimensionForm(request.POST)
		if form.is_valid():
			form.save()
			messages.success(request, 'Dimensión creada correctamente.')
			return redirect('diagnostico:lista_dimensiones')
	else:
		form = DimensionForm()
	return render(request, 'diagnostico/crear_dimension.html', {'form': form})

# 9. editar_dimension
@login_required
@permission_required('diagnostico.change_dimension', raise_exception=True)
def editar_dimension(request, pk):
	dimension = get_object_or_404(Dimension, pk=pk)
	if request.method == 'POST':
		form = DimensionForm(request.POST, instance=dimension)
		if form.is_valid():
			form.save()
			messages.success(request, 'Dimensión actualizada correctamente.')
			return redirect('diagnostico:lista_dimensiones')
	else:
		form = DimensionForm(instance=dimension)
	return render(request, 'diagnostico/editar_dimension.html', {'form': form, 'dimension': dimension})

# 10. eliminar_dimension
@login_required
@permission_required('diagnostico.delete_dimension', raise_exception=True)
def eliminar_dimension(request, pk):
	dimension = get_object_or_404(Dimension, pk=pk)
	if request.method == 'POST':
		dimension.delete()
		messages.success(request, 'Dimensión eliminada correctamente.')
		return redirect('diagnostico:lista_dimensiones')
	return render(request, 'diagnostico/eliminar_dimension.html', {'dimension': dimension})
