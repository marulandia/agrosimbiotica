
# --- WIZARD Campaña Anual Agrícola ---
from .forms import CampaniaAgricolaForm, CampaniaEspecieForm, CampaniaEspecieTemporalidadForm, CampaniaLaborForm, CampaniaResiduoForm
from .models import CampaniaAgricola, CampaniaEspecie, CampaniaEspecieTemporalidad, CampaniaLabor, CampaniaResiduo
import json, os
from django.conf import settings
from django.forms import modelformset_factory, formset_factory
from django.views.generic import CreateView, DetailView
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

def campania_agricola_wizard(request):
    paso = int(request.GET.get('paso', 1))
    context = {'paso': paso}

    # Paso 1: Datos de campaña
    if paso == 1:
        if request.method == 'POST':
            form = CampaniaAgricolaForm(request.POST)
            if form.is_valid():
                campania = form.save()
                return redirect(f'?paso=2&campania_id={campania.id}')
        else:
            form = CampaniaAgricolaForm()
        context['form'] = form
        return render(request, 'accounts/campania_agricola/paso1_cabecera.html', context)

    # Paso 2: Actividad y especies (dinámico desde JSON)
    if paso == 2:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        # Cargar actividades desde JSON
        especies_json_path = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', 'especies_por_actividad.json')
        with open(especies_json_path, encoding='utf-8') as f:
            especies_data = json.load(f)
        actividades = [(k, v['nombre']) for k, v in especies_data.items() if k != 'default']
        if request.method == 'POST':
            actividad = request.POST.get('actividad_codigo')
            especies = request.POST.getlist('especies')
            campania.actividad_codigo = actividad
            campania.save()
            # Guardar especies seleccionadas
            for cod in especies:
                nombre = next((e['nombre'] for e in especies_data[actividad]['especies'] if e['codigo'] == cod), cod)
                CampaniaEspecie.objects.create(campania=campania, especie_codigo=cod, especie_nombre=nombre, superficie_ha=0)
            return redirect(f'?paso=3&campania_id={campania.id}')
        else:
            actividad_actual = campania.actividad_codigo or ''
            especies_opciones = especies_data.get(actividad_actual, {}).get('especies', []) if actividad_actual else []
        context.update({
            'campania': campania,
            'actividades': actividades,
            'especies_opciones': especies_opciones,
        })
        return render(request, 'accounts/campania_agricola/paso2_actividad_especies.html', context)

    # (Pasos siguientes: estructura base, se implementarán en detalle después)
    # Paso 3: Ficha por especie
    if paso == 3:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        especies = campania.especies.all()
        EspecieFormSet = modelformset_factory(CampaniaEspecie, form=CampaniaEspecieForm, extra=0)
        if request.method == 'POST':
            formset = EspecieFormSet(request.POST, queryset=especies)
            if formset.is_valid():
                formset.save()
                return redirect(f'?paso=4&campania_id={campania.id}')
        else:
            formset = EspecieFormSet(queryset=especies)
        context.update({'campania': campania, 'formset': formset})
        return render(request, 'accounts/campania_agricola/paso3_ficha_especie.html', context)

    # Paso 4: Temporalidad por especie
    if paso == 4:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        especies = campania.especies.all()
        TemporalidadFormSet = formset_factory(CampaniaEspecieTemporalidadForm, extra=0)
        initial = []
        especie_ids = []
        for especie in especies:
            temp = especie.temporalidades.first()
            especie_ids.append(especie.id)
            if temp:
                initial.append({
                    'mes_inicio_siembra': temp.mes_inicio_siembra,
                    'mes_inicio_cosecha': temp.mes_inicio_cosecha,
                    'mes_fin_cosecha': temp.mes_fin_cosecha,
                    'meses_intensidad': temp.meses_intensidad,
                    'cosecha_escalonada': temp.cosecha_escalonada,
                })
            else:
                initial.append({})
        if request.method == 'POST':
            formset = TemporalidadFormSet(request.POST, initial=initial)
            if formset.is_valid():
                for i, form in enumerate(formset):
                    especie = especies[i]
                    temp, _ = CampaniaEspecieTemporalidad.objects.get_or_create(especie=especie)
                    temp.mes_inicio_siembra = form.cleaned_data['mes_inicio_siembra']
                    temp.mes_inicio_cosecha = form.cleaned_data['mes_inicio_cosecha']
                    temp.mes_fin_cosecha = form.cleaned_data['mes_fin_cosecha']
                    temp.meses_intensidad = form.cleaned_data['meses_intensidad']
                    temp.cosecha_escalonada = form.cleaned_data['cosecha_escalonada']
                    temp.save()
                return redirect(f'?paso=5&campania_id={campania.id}')
        else:
            formset = TemporalidadFormSet(initial=initial)
        especie_nombres = [e.especie_nombre for e in especies]
        context.update({'campania': campania, 'formset': formset, 'especie_nombres': especie_nombres})
        return render(request, 'accounts/campania_agricola/paso4_temporalidad.html', context)

    # Paso 5: Labores realizadas
    if paso == 5:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        # Cargar labores desde JSON según actividad
        import os, json
        labores_json_path = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', 'labores_por_actividad.json')
        with open(labores_json_path, encoding='utf-8') as f:
            labores_data = json.load(f)
        actividad = campania.actividad_codigo
        labores_opciones = labores_data.get(actividad, {}).get('labores', [])
        if request.method == 'POST':
            labores_seleccionadas = request.POST.getlist('labores')
            # Limpiar labores previas
            campania.labores.all().delete()
            # Guardar nuevas labores
            for labor in labores_opciones:
                if labor['codigo'] in labores_seleccionadas:
                    CampaniaLabor.objects.create(
                        campania=campania,
                        labor_codigo=labor['codigo'],
                        labor_nombre=labor['nombre']
                    )
            return redirect(f'?paso=6&campania_id={campania.id}')
        labores_actuales = set(campania.labores.values_list('labor_codigo', flat=True))
        context.update({'campania': campania, 'labores_opciones': labores_opciones, 'labores_actuales': labores_actuales})
        return render(request, 'accounts/campania_agricola/paso5_labores.html', context)

    # Paso 6: Residuos por labor
    if paso == 6:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        # Cargar matriz de residuos desde JSON según actividad y labores
        import os, json
        matriz_json_path = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', 'matriz_residuos.json')
        with open(matriz_json_path, encoding='utf-8') as f:
            matriz_data = json.load(f)
        actividad = campania.actividad_codigo
        labores = list(campania.labores.all())
        residuos_por_labor = []
        for labor in labores:
            residuos = matriz_data.get(actividad, {}).get(labor.labor_codigo, [])
            residuos_guardados = {r.residuo_codigo: r for r in campania.residuos.filter(labor_codigo=labor.labor_codigo)}
            residuos_labor = []
            for residuo in residuos:
                r_guardado = residuos_guardados.get(residuo['codigo'])
                residuos_labor.append({
                    'codigo': residuo['codigo'],
                    'nombre': residuo['nombre'],
                    'descripcion': residuo.get('descripcion', ''),
                    'generado': r_guardado.generado if r_guardado else False,
                    'cantidad': r_guardado.cantidad if r_guardado else '',
                    'unidad': r_guardado.unidad if r_guardado else '',
                    'periodicidad': r_guardado.periodicidad if r_guardado else '',
                    'metodo_estimacion': r_guardado.metodo_estimacion if r_guardado else '',
                    'ler_codigo': r_guardado.ler_codigo if r_guardado else '',
                    'ler_descripcion': r_guardado.ler_descripcion if r_guardado else '',
                })
            residuos_por_labor.append({'labor': labor, 'residuos': residuos_labor})
        if request.method == 'POST':
            # Limpiar residuos previos
            campania.residuos.all().delete()
            for labor in labores:
                residuos = matriz_data.get(actividad, {}).get(labor.labor_codigo, [])
                for residuo in residuos:
                    codigo = residuo['codigo']
                    generado = request.POST.get(f'generado_{labor.labor_codigo}_{codigo}') == 'on'
                    cantidad = request.POST.get(f'cantidad_{labor.labor_codigo}_{codigo}') or None
                    unidad = request.POST.get(f'unidad_{labor.labor_codigo}_{codigo}') or ''
                    periodicidad = request.POST.get(f'periodicidad_{labor.labor_codigo}_{codigo}') or ''
                    metodo_estimacion = request.POST.get(f'metodo_estimacion_{labor.labor_codigo}_{codigo}') or ''
                    ler_codigo = request.POST.get(f'ler_codigo_{labor.labor_codigo}_{codigo}') or ''
                    ler_descripcion = request.POST.get(f'ler_descripcion_{labor.labor_codigo}_{codigo}') or ''
                    if generado:
                        CampaniaResiduo.objects.create(
                            campania=campania,
                            labor_codigo=labor.labor_codigo,
                            residuo_codigo=codigo,
                            residuo_nombre=residuo['nombre'],
                            generado=generado,
                            cantidad=cantidad,
                            unidad=unidad,
                            periodicidad=periodicidad,
                            metodo_estimacion=metodo_estimacion,
                            ler_codigo=ler_codigo,
                            ler_descripcion=ler_descripcion
                        )
            return redirect(f'?paso=7&campania_id={campania.id}')
        context.update({'campania': campania, 'residuos_por_labor': residuos_por_labor})
        return render(request, 'accounts/campania_agricola/paso6_residuos.html', context)

    # Paso 7: Resumen
    if paso == 7:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        # Aquí se mostrará el resumen
        context.update({'campania': campania})
        return render(request, 'accounts/campania_agricola/paso7_resumen.html', context)
# --- Vista genérica para perfiles estructurales de cualquier macrosector ---
from django.utils.text import slugify

class PerfilEstructuralCreateView(CreateView):
    template_name = "accounts/perfil_estructural_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.perfil = self.kwargs['perfil']
        self.establecimiento_id = self.kwargs['establecimiento_id']
        ModelClass, FormClass = PERFIL_FORM_MAP[self.perfil]
        self.model = ModelClass
        self.form_class = FormClass
        if ModelClass.objects.filter(establecimiento_id=self.establecimiento_id).exists():
            return redirect('perfil_estructural_detail', perfil=self.perfil, establecimiento_id=self.establecimiento_id)
        return super().dispatch(request, *args, **kwargs)

    def get_form_class(self):
        return PERFIL_FORM_MAP[self.kwargs['perfil']][1]

    def form_valid(self, form):
        form.instance.establecimiento_id = self.kwargs['establecimiento_id']
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('perfil_estructural_detail', kwargs={
            'perfil': self.kwargs['perfil'],
            'establecimiento_id': self.object.establecimiento_id
        })

class PerfilEstructuralDetailView(DetailView):
    template_name = "accounts/perfil_estructural_detail.html"

    def get_object(self):
        perfil = self.kwargs['perfil']
        establecimiento_id = self.kwargs['establecimiento_id']
        ModelClass, _ = PERFIL_FORM_MAP[perfil]
        return ModelClass.objects.get(establecimiento_id=establecimiento_id)
from .models import (
    Establecimiento, SECTORIAL_PERFIL_MAP, PerfilAgricola, PerfilGanadero, PerfilServiciosAgricolas, PerfilForestal, PerfilPesca, PerfilAcuicultura, ProduccionAnualEstablecimiento
)
from .forms import (
    PerfilAgricolaForm, PerfilGanaderoForm, PerfilServiciosAgricolasForm, PerfilForestalForm, PerfilPescaForm, PerfilAcuiculturaForm, ProduccionAnualEstablecimientoForm
)
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import CreateView, DetailView

# --- Perfiles estructurales Macrosector A ---
PERFIL_FORM_MAP = {
    'PerfilAgricola': (PerfilAgricola, PerfilAgricolaForm),
    'PerfilGanadero': (PerfilGanadero, PerfilGanaderoForm),
    'PerfilServiciosAgricolas': (PerfilServiciosAgricolas, PerfilServiciosAgricolasForm),
    'PerfilForestal': (PerfilForestal, PerfilForestalForm),
    'PerfilPesca': (PerfilPesca, PerfilPescaForm),
    'PerfilAcuicultura': (PerfilAcuicultura, PerfilAcuiculturaForm),
}

def perfil_estructural_view(request, establecimiento_id, perfil):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    ModelClass, FormClass = PERFIL_FORM_MAP[perfil]
    try:
        instance = getattr(establecimiento, f'{perfil.lower()}')
    except AttributeError:
        instance = None
    if instance:
        return render(request, 'accounts/perfil_estructural_detail.html', {'perfil': perfil, 'obj': instance, 'establecimiento': establecimiento})
    else:
        return redirect('perfil_estructural_edit', establecimiento_id=establecimiento.id, perfil=perfil)

class PerfilAgricolaCreateView(CreateView):
    model = PerfilAgricola
    form_class = PerfilAgricolaForm
    template_name = "accounts/perfil_agricola_form.html"

    def dispatch(self, request, *args, **kwargs):
        # Solo permitir crear si no existe para el establecimiento
        establecimiento_id = kwargs.get('establecimiento_id')
        if PerfilAgricola.objects.filter(establecimiento_id=establecimiento_id).exists():
            messages.info(request, "Ya existe un perfil agrícola para este establecimiento.")
            return redirect('perfil_agricola_detail', establecimiento_id=establecimiento_id)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        establecimiento_id = self.kwargs.get('establecimiento_id')
        form.instance.establecimiento_id = establecimiento_id
        messages.success(self.request, "Perfil agrícola guardado correctamente.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('perfil_agricola_detail', kwargs={'establecimiento_id': self.object.establecimiento_id})

class PerfilAgricolaDetailView(DetailView):
    model = PerfilAgricola
    template_name = "accounts/perfil_agricola_detail.html"

    def get_object(self):
        establecimiento_id = self.kwargs.get('establecimiento_id')
        return PerfilAgricola.objects.get(establecimiento_id=establecimiento_id)

def perfil_estructural_edit(request, establecimiento_id, perfil):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    ModelClass, FormClass = PERFIL_FORM_MAP[perfil]
    instance = getattr(establecimiento, f'{perfil.lower()}', None)
    if request.method == 'POST':
        form = FormClass(request.POST, instance=instance)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.establecimiento = establecimiento
            obj.save()
            messages.success(request, f'{perfil} guardado correctamente.')
            return redirect('perfil_estructural', establecimiento_id=establecimiento.id, perfil=perfil)
    else:
        form = FormClass(instance=instance)
    return render(request, 'accounts/perfil_estructural_form.html', {'form': form, 'perfil': perfil, 'establecimiento': establecimiento})

def perfil_estructural_delete(request, establecimiento_id, perfil):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    ModelClass, _ = PERFIL_FORM_MAP[perfil]
    instance = getattr(establecimiento, f'{perfil.lower()}', None)
    if instance:
        instance.delete()
        messages.success(request, f'{perfil} eliminado.')
    return redirect('perfil_estructural', establecimiento_id=establecimiento.id, perfil=perfil)

# --- Producción anual ---
def produccion_anual_list(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    producciones = establecimiento.producciones_anuales.all()
    return render(request, 'accounts/produccion_anual_list.html', {'establecimiento': establecimiento, 'producciones': producciones})

def produccion_anual_create(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    if request.method == 'POST':
        form = ProduccionAnualEstablecimientoForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.establecimiento = establecimiento
            obj.save()
            messages.success(request, 'Producción anual registrada.')
            return redirect('produccion_anual_list', establecimiento_id=establecimiento.id)
    else:
        form = ProduccionAnualEstablecimientoForm()
    return render(request, 'accounts/produccion_anual_form.html', {'form': form, 'establecimiento': establecimiento})

def produccion_anual_edit(request, establecimiento_id, pk):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    obj = get_object_or_404(ProduccionAnualEstablecimiento, pk=pk, establecimiento=establecimiento)
    if request.method == 'POST':
        form = ProduccionAnualEstablecimientoForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producción anual actualizada.')
            return redirect('produccion_anual_list', establecimiento_id=establecimiento.id)
    else:
        form = ProduccionAnualEstablecimientoForm(instance=obj)
    return render(request, 'accounts/produccion_anual_form.html', {'form': form, 'establecimiento': establecimiento})

def produccion_anual_delete(request, establecimiento_id, pk):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    obj = get_object_or_404(ProduccionAnualEstablecimiento, pk=pk, establecimiento=establecimiento)
    obj.delete()
    messages.success(request, 'Producción anual eliminada.')
    return redirect('produccion_anual_list', establecimiento_id=establecimiento.id)

# --- IMPORTS ---
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, UserChangeForm, PasswordChangeForm
from django.contrib.auth.models import User
from .models import EmpresaProfile, Establecimiento
from .forms import EmpresaForm, EstablecimientoForm
from .forms import UserRegisterForm


# --- VIEWS ---

# Pregunta si desea inscribir empresa ahora o después
@login_required
def pregunta_inscribir_empresa(request):
    if request.method == 'POST':
        respuesta = request.POST.get('respuesta')
        if respuesta == 'si':
            return redirect('usuarios:crear_empresa')
        else:
            return redirect('usuarios:login')
    return render(request, 'pregunta_inscribir_empresa.html')



# LISTA DE ESTABLECIMIENTOS DE LA EMPRESA DEL USUARIO
@login_required
def lista_establecimientos(request):
    empresa = get_object_or_404(EmpresaProfile, user=request.user)
    establecimientos = empresa.establecimientos.all()
    return render(request, 'establecimientos/lista_establecimientos.html', {
        'establecimientos': establecimientos,
        'empresa': empresa
    })




# DETALLE DE ESTABLECIMIENTO (por id)
@login_required
def detalle_establecimiento(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, id=establecimiento_id, empresa__user=request.user)
    ofertas_residuo = establecimiento.ofertas_residuo.all()
    demandas_residuo = establecimiento.demandas_residuo.all()
    return render(request, 'establecimientos/perfil_establecimiento.html', {
        'establecimiento': establecimiento,
        'ofertas_residuo': ofertas_residuo,
        'demandas_residuo': demandas_residuo
    })




# CREAR ESTABLECIMIENTO
@login_required
@login_required
def crear_establecimiento(request, empresa_pk):
    empresa = get_object_or_404(EmpresaProfile, pk=empresa_pk, user=request.user)
    if request.method == 'POST':
        form = EstablecimientoForm(request.POST)
        if form.is_valid():
            establecimiento = form.save(commit=False)
            establecimiento.empresa = empresa
            establecimiento.save()
            messages.success(request, f'Establecimiento "{establecimiento.nombre_establecimiento}" creado exitosamente.')
            return redirect('usuarios:perfil_empresa', pk=empresa.pk)
    else:
        form = EstablecimientoForm()
    return render(request, 'establecimientos/crear_establecimiento.html', {'form': form, 'empresa_id': empresa.pk, 'empresa': empresa})




# EDITAR ESTABLECIMIENTO
@login_required
def editar_establecimiento(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, id=establecimiento_id, empresa__user=request.user)
    if request.method == 'POST':
        form = EstablecimientoForm(request.POST, instance=establecimiento)
        if form.is_valid():
            form.save()
            messages.success(request, f'Establecimiento "{establecimiento.nombre_establecimiento}" actualizado exitosamente.')
            return redirect('usuarios:perfil_empresa', pk=establecimiento.empresa.pk)
    else:
        form = EstablecimientoForm(instance=establecimiento)
    return render(request, 'establecimientos/editar_establecimiento.html', {'form': form, 'establecimiento': establecimiento})




# ELIMINAR ESTABLECIMIENTO
@login_required
def eliminar_establecimiento(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, id=establecimiento_id, empresa__user=request.user)
    empresa_pk = establecimiento.empresa.pk
    if request.method == 'POST':
        nombre = establecimiento.nombre_establecimiento
        establecimiento.delete()
        messages.success(request, f'Establecimiento "{nombre}" eliminado exitosamente.')
        return redirect('usuarios:perfil_empresa', pk=empresa_pk)
    return render(request, 'establecimientos/eliminar_establecimiento.html', {'establecimiento': establecimiento})





# Registro de usuario (solo datos personales)
def crear_usuario(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=True)
            login(request, user)
            return redirect('usuarios:perfil_usuario')
    else:
        form = UserRegisterForm()

    return render(request, 'usuario/crear_usuario.html', {'form': form})




# LISTA DE EMPRESAS
@login_required
def lista_empresas(request):
    empresas = EmpresaProfile.objects.all()
    return render(request, 'empresas/lista_empresas.html', {'empresas': empresas})








# ELIMINAR EMPRESA
@login_required
def eliminar_empresa(request, pk):
    empresa = get_object_or_404(EmpresaProfile, pk=pk, user=request.user)
    if request.method == 'POST':
        nombre_empresa = empresa.empresa
        empresa.delete()
        messages.success(request, f'Empresa "{nombre_empresa}" eliminada exitosamente.')
        # Si aún tiene empresas, redirigir a perfil_usuario, si no, a logout
        if EmpresaProfile.objects.filter(user=request.user).exists():
            return redirect('usuarios:perfil_usuario')
        else:
            return redirect('usuarios:logout')
    return render(request, 'empresas/eliminar_empresa.html', {'empresa': empresa})





# Registro de empresa (solo datos de empresa y contacto)
@login_required
def crear_empresa(request):
    import json
    import logging
    import time
    logger = logging.getLogger(__name__)
    start_time = time.time()
    logger.info(f"[crear_empresa] request method: {request.method}, user: {request.user}")
    try:
        if request.method == 'POST':
            form = EmpresaForm(request.POST)
            if form.is_valid():
                empresa = form.save(commit=False)
                empresa.user = request.user
                empresa.rol = form.cleaned_data.get('rol')
                empresa.macrosector = form.cleaned_data.get('macrosector')
                # Parsear actividades económicas (arrays JSON)
                actividades_economicas = request.POST.get('actividades_economicas', '[]')
                actividad_economica_codigos = request.POST.get('actividad_economica_codigos', '[]')
                try:
                    empresa.actividades_economicas = json.loads(actividades_economicas) if actividades_economicas else []
                    empresa.actividad_economica_codigos = json.loads(actividad_economica_codigos) if actividad_economica_codigos else []
                except json.JSONDecodeError:
                    empresa.actividades_economicas = []
                    empresa.actividad_economica_codigos = []
                empresa.save()
                form.save_m2m()  # Para roles_secundarios
                from .models import Establecimiento
                Establecimiento.objects.create(
                    empresa=empresa,
                    nombre_establecimiento=empresa.empresa,  # Usar nombre de la empresa
                    direccion=empresa.calle_numero,
                    comuna=empresa.comuna,
                    region=empresa.region,
                    provincia=empresa.provincia,
                    tipo_establecimiento="Principal"
                )
                messages.success(request, 'EMPRESA CREADA CON ÉXITO')
                logger.info(f"[crear_empresa] Empresa creada: {empresa.empresa}")
                logger.info(f"[crear_empresa] Tiempo de ejecución: {time.time() - start_time:.2f}s")
                return redirect('usuarios:perfil_usuario')  # Redirigir a perfil de usuario para ver todas las empresas
            else:
                # Form inválido: mostrar errores específicos
                error_msg = 'Error al crear empresa. '
                for field, errors in form.errors.items():
                    error_msg += f'{field}: {', '.join(errors)}. '
                messages.error(request, error_msg)
                logger.error(f"[crear_empresa] Form errors: {error_msg}")
        else:
            form = EmpresaForm()
        user_data = {
            'nombre': request.user.first_name,
            'apellido': request.user.last_name,
            'correo': request.user.email,
            'telefono': getattr(request.user, 'telefono', ''),
        }
        logger.info(f"[crear_empresa] Renderizando formulario. Tiempo de ejecución: {time.time() - start_time:.2f}s")
        return render(request, 'empresas/crear_empresa.html', {'form': form, 'user_data': user_data})
    except Exception as e:
        logger.exception(f"[crear_empresa] Exception: {e}")
        messages.error(request, f"Error inesperado: {e}")
        return render(request, 'empresas/crear_empresa.html', {'form': EmpresaForm(), 'user_data': {}})




# Perfil de empresa 
@login_required
@login_required
def perfil_empresa(request, pk):
    empresa = get_object_or_404(EmpresaProfile, pk=pk, user=request.user)
    establecimientos = empresa.establecimientos.all()
    return render(request, 'empresas/perfil_empresa.html', {'empresa': empresa, 'establecimientos': establecimientos})


# Login
def login_usuario(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            # Clear all messages after successful login
            list(messages.get_messages(request))
            try:
                empresa = EmpresaProfile.objects.get(user=user)
                return redirect('usuarios:perfil_empresa', pk=empresa.pk)
            except EmpresaProfile.DoesNotExist:
                return redirect('usuarios:perfil_usuario')
        else:
            messages.error(request, 'Credenciales incorrectas.')
    else:
        form = AuthenticationForm()
        # Clear any lingering messages on GET
        list(messages.get_messages(request))
    return render(request, 'login.html', {'form': form})

# Logout
@login_required
def logout_usuario(request):
    logout(request)
    return redirect('usuarios:login')



# Edición de perfil de empresa
@login_required
def editar_empresa(request, pk):
    import json
    empresa = get_object_or_404(EmpresaProfile, pk=pk, user=request.user)
    if request.method == 'POST':
        form = EmpresaForm(request.POST, instance=empresa)
        if form.is_valid():
            empresa = form.save(commit=False)
            
            # Parsear actividades económicas (arrays JSON)
            actividades_economicas = request.POST.get('actividades_economicas', '[]')
            actividad_economica_codigos = request.POST.get('actividad_economica_codigos', '[]')
            try:
                empresa.actividades_economicas = json.loads(actividades_economicas) if actividades_economicas else []
                empresa.actividad_economica_codigos = json.loads(actividad_economica_codigos) if actividad_economica_codigos else []
            except json.JSONDecodeError:
                empresa.actividades_economicas = []
                empresa.actividad_economica_codigos = []
            
            empresa.save()
            form.save_m2m()
            return redirect('usuarios:perfil_empresa', pk=empresa.pk)
    else:
        form = EmpresaForm(instance=empresa)
        # Serializar arrays para JavaScript
        empresa.actividades_economicas_json = json.dumps(empresa.actividades_economicas or [])
        empresa.actividad_economica_codigos_json = json.dumps(empresa.actividad_economica_codigos or [])
    return render(request, 'empresas/editar_empresa.html', {'form': form})


# --- CRUD USUARIO ---
from django.contrib.auth import update_session_auth_hash

# Ver perfil de usuario
@login_required
def perfil_usuario(request):
    # Listar todas las empresas asociadas a este usuario
    empresas = EmpresaProfile.objects.filter(user=request.user)
    # Obtener todos los establecimientos de las empresas del usuario
    establecimientos = Establecimiento.objects.filter(empresa__user=request.user).select_related('empresa')
    return render(request, 'usuario/perfil_usuario.html', {'user': request.user, 'empresas': empresas, 'establecimientos': establecimientos})

# Editar usuario
@login_required
def editar_usuario(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.user != user:
        return redirect('usuarios:perfil_usuario')
    from .forms import UserRegisterForm
    if request.method == 'POST':
        form = UserRegisterForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('usuarios:perfil_usuario')
    else:
        form = UserRegisterForm(instance=user)
    return render(request, 'usuario/editar_usuario.html', {'form': form, 'user': user})

# Eliminar usuario
@login_required
def eliminar_usuario(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.user != user:
        return redirect('usuarios:perfil_usuario')
    if request.method == 'POST':
        user.delete()
        return redirect('usuarios:logout')
    return render(request, 'usuario/eliminar_usuario.html', {'user': user})

# Cambiar contraseña
@login_required
def cambiar_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Contraseña cambiada correctamente.')
            return redirect('usuarios:perfil_usuario')
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, 'usuario/cambiar_password.html', {'form': form})


