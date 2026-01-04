from django.contrib.auth.decorators import login_required, permission_required, user_passes_test
from django.shortcuts import render, get_object_or_404, redirect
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
		diagnosticos = Cuestionario.objects.filter(establecimiento=establecimiento_seleccionado).order_by('-fecha_inicio')
	context = {
		'establecimientos': establecimientos,
		'establecimiento_seleccionado': establecimiento_seleccionado,
		'diagnosticos': diagnosticos,
	}
	return render(request, 'diagnostico/historico.html', context)



# 1. diagnostico (landing del módulo)
def diagnostico(request):
	return render(request, 'diagnostico/diagnostico.html')

# 2. iniciar_diagnostico
@login_required
def iniciar_diagnostico(request):
	from accounts.models import EmpresaProfile
	empresa = EmpresaProfile.objects.filter(user=request.user).first()
	if not empresa or not Establecimiento.objects.filter(empresa=empresa).exists():
		# Redirigir a registro de persona jurídica si no tiene empresa ni establecimiento
		return redirect('usuarios:crear_usuario')
	establecimientos = Establecimiento.objects.filter(empresa=empresa)
	mensaje_error = None
	if request.method == 'POST':
		form = CuestionarioForm(request.POST)
		establecimiento_id = request.POST.get('establecimiento_id')
		est_obj = establecimientos.filter(id=establecimiento_id).first() if establecimiento_id else None
		if form.is_valid() and est_obj:
			cuestionario = form.save(commit=False)
			cuestionario.establecimiento = est_obj
			cuestionario.fecha_inicio = timezone.now()
			cuestionario.save()
			return redirect('diagnostico:responder_pregunta', cuestionario_id=cuestionario.id, pregunta_id=Pregunta.objects.order_by('dimension__id', 'id').first().id)
		elif not est_obj:
			mensaje_error = "Debes seleccionar un establecimiento válido para el diagnóstico."
	else:
		form = CuestionarioForm()
	return render(request, 'diagnostico/iniciar_diagnostico.html', {
		'form': form,
		'establecimientos': establecimientos,
		'mensaje': mensaje_error,
		'mostrar_registro': False
	})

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
@login_required
def iniciar_diagnostico(request):
	if request.method == 'POST':
		form = CuestionarioForm(request.POST)
		if form.is_valid():
			cuestionario = form.save(commit=False)
			cuestionario.usuario = request.user
			cuestionario.fecha_inicio = timezone.now()
			cuestionario.save()
			return redirect('diagnostico:responder_dimension', cuestionario_id=cuestionario.id, dimension_id=Dimension.objects.first().id)
	else:
		form = CuestionarioForm()
	return render(request, 'diagnostico/iniciar_diagnostico.html', {'form': form})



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
			preguntas = Pregunta.objects.order_by('dimension__id', 'orden')
			idx = list(preguntas).index(pregunta)
			if idx + 1 < preguntas.count():
				siguiente_pregunta = preguntas[idx + 1]
				return redirect('diagnostico:responder_pregunta', cuestionario_id=cuestionario.id, pregunta_id=siguiente_pregunta.id)
			else:
				return redirect('diagnostico:resumen_diagnostico', cuestionario_id=cuestionario.id)
	else:
		form = RespuestaForm(instance=respuesta)
	total_preguntas = Pregunta.objects.count()
	orden = list(Pregunta.objects.order_by('dimension__id', 'orden')).index(pregunta) + 1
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
			r.valor for r in respuestas if r.pregunta.dimension == dim
		)
	puntaje_total = sum(r.valor for r in respuestas)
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
