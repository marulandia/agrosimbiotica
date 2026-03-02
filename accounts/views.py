"""
Vistas principales de la aplicacion accounts.
Incluye: autenticacion, gestion de usuarios, empresas, establecimientos,
perfiles estructurales, produccion anual y wizard de campania agricola.
"""
import json
import os
import logging
import time

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.models import User
from django.forms import modelformset_factory, formset_factory
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_http_methods
from django.views.generic import CreateView, DetailView

from .models import (
    CampaniaAgricola,
    CampaniaEspecie,
    CampaniaEspecieTemporalidad,
    CampaniaLabor,
    CampaniaResiduo,
    EmpresaProfile,
    Establecimiento,
    PerfilAgricola,
    PerfilGanadero,
    PerfilServiciosAgricolas,
    PerfilForestal,
    PerfilPesca,
    PerfilAcuicultura,
    ProduccionAnualEstablecimiento,
    SECTORIAL_PERFIL_MAP,
    PerfilSectorial,
)
from .forms import (
    CampaniaAgricolaForm,
    CampaniaEspecieForm,
    CampaniaEspecieTemporalidadForm,
    CampaniaLaborForm,
    CampaniaResiduoForm,
    EmpresaForm,
    EstablecimientoForm,
    PerfilAgricolaForm,
    PerfilGanaderoForm,
    PerfilServiciosAgricolasForm,
    PerfilForestalForm,
    PerfilPescaForm,
    PerfilAcuiculturaForm,
    ProduccionAnualEstablecimientoForm,
    UserRegisterForm,
)
from .sectorial_schemas import get_schema_por_sectorial

logger = logging.getLogger(__name__)


# =============================================
# MAPA DE PERFILES ESTRUCTURALES
# =============================================

PERFIL_FORM_MAP = {
    'PerfilAgricola': (PerfilAgricola, PerfilAgricolaForm),
    'PerfilGanadero': (PerfilGanadero, PerfilGanaderoForm),
    'PerfilServiciosAgricolas': (PerfilServiciosAgricolas, PerfilServiciosAgricolasForm),
    'PerfilForestal': (PerfilForestal, PerfilForestalForm),
    'PerfilPesca': (PerfilPesca, PerfilPescaForm),
    'PerfilAcuicultura': (PerfilAcuicultura, PerfilAcuiculturaForm),
}


# =============================================
# AUTENTICACION
# =============================================

def login_usuario(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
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
        list(messages.get_messages(request))
    return render(request, 'login.html', {'form': form})


@login_required
def logout_usuario(request):
    logout(request)
    return redirect('usuarios:login')


# =============================================
# CRUD USUARIO
# =============================================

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


@login_required
def perfil_usuario(request):
    empresas = EmpresaProfile.objects.filter(user=request.user)
    establecimientos = Establecimiento.objects.filter(empresa__user=request.user).select_related('empresa')
    return render(request, 'usuario/perfil_usuario.html', {
        'user': request.user,
        'empresas': empresas,
        'establecimientos': establecimientos,
    })


@login_required
def editar_usuario(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.user != user:
        return redirect('usuarios:perfil_usuario')
    if request.method == 'POST':
        form = UserRegisterForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('usuarios:perfil_usuario')
    else:
        form = UserRegisterForm(instance=user)
    return render(request, 'usuario/editar_usuario.html', {'form': form, 'user': user})


@login_required
def eliminar_usuario(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.user != user:
        return redirect('usuarios:perfil_usuario')
    if request.method == 'POST':
        user.delete()
        return redirect('usuarios:logout')
    return render(request, 'usuario/eliminar_usuario.html', {'user': user})


@login_required
def cambiar_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Contrasena cambiada correctamente.')
            return redirect('usuarios:perfil_usuario')
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, 'usuario/cambiar_password.html', {'form': form})


# =============================================
# CRUD EMPRESA
# =============================================

@login_required
def pregunta_inscribir_empresa(request):
    if request.method == 'POST':
        respuesta = request.POST.get('respuesta')
        if respuesta == 'si':
            return redirect('usuarios:crear_empresa')
        else:
            return redirect('usuarios:login')
    return render(request, 'pregunta_inscribir_empresa.html')


@login_required
def crear_empresa(request):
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
                # Parsear actividades economicas (arrays JSON)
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
                Establecimiento.objects.create(
                    empresa=empresa,
                    nombre_establecimiento=empresa.empresa,
                    direccion=empresa.calle_numero,
                    comuna=empresa.comuna,
                    region=empresa.region,
                    provincia=empresa.provincia,
                    tipo_establecimiento="Principal"
                )
                messages.success(request, 'Sus datos se han guardado con exito.')
                logger.info(f"[crear_empresa] Empresa creada: {empresa.empresa} en {time.time() - start_time:.2f}s")
                return redirect('usuarios:perfil_usuario')
            else:
                error_msg = 'Error al crear empresa. '
                for field, errors in form.errors.items():
                    error_msg += f"{field}: {', '.join(errors)}. "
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
        return render(request, 'empresas/crear_empresa.html', {'form': form, 'user_data': user_data})
    except Exception as e:
        logger.exception(f"[crear_empresa] Exception: {e}")
        messages.error(request, f"Error inesperado: {e}")
        return render(request, 'empresas/crear_empresa.html', {'form': EmpresaForm(), 'user_data': {}})


@login_required
def perfil_empresa(request, pk):
    empresa = get_object_or_404(EmpresaProfile, pk=pk, user=request.user)
    establecimientos = empresa.establecimientos.all()
    return render(request, 'empresas/perfil_empresa.html', {
        'empresa': empresa,
        'establecimientos': establecimientos,
    })


@login_required
def editar_empresa(request, pk):
    empresa = get_object_or_404(EmpresaProfile, pk=pk, user=request.user)
    if request.method == 'POST':
        form = EmpresaForm(request.POST, instance=empresa)
        if form.is_valid():
            empresa = form.save(commit=False)
            # Parsear actividades economicas (arrays JSON)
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
        empresa.actividades_economicas_json = json.dumps(empresa.actividades_economicas or [])
        empresa.actividad_economica_codigos_json = json.dumps(empresa.actividad_economica_codigos or [])
    return render(request, 'empresas/editar_empresa.html', {'form': form})


@login_required
def eliminar_empresa(request, pk):
    empresa = get_object_or_404(EmpresaProfile, pk=pk, user=request.user)
    if request.method == 'POST':
        nombre_empresa = empresa.empresa
        empresa.delete()
        messages.success(request, f'Empresa "{nombre_empresa}" eliminada exitosamente.')
        if EmpresaProfile.objects.filter(user=request.user).exists():
            return redirect('usuarios:perfil_usuario')
        else:
            return redirect('usuarios:logout')
    return render(request, 'empresas/eliminar_empresa.html', {'empresa': empresa})


@login_required
def lista_empresas(request):
    empresas = EmpresaProfile.objects.all()
    return render(request, 'empresas/lista_empresas.html', {'empresas': empresas})


# =============================================
# CRUD ESTABLECIMIENTOS
# =============================================

@login_required
def lista_establecimientos(request):
    empresa = get_object_or_404(EmpresaProfile, user=request.user)
    establecimientos = empresa.establecimientos.all()
    return render(request, 'establecimientos/lista_establecimientos.html', {
        'establecimientos': establecimientos,
        'empresa': empresa,
    })


@login_required
def detalle_establecimiento(request, establecimiento_id):
    import json
    from django.conf import settings
    from pathlib import Path
    establecimiento = get_object_or_404(Establecimiento, id=establecimiento_id, empresa__user=request.user)
    ofertas_residuo = establecimiento.ofertas_residuo.all()
    demandas_residuo = establecimiento.demandas_residuo.all()

    # Cargar estructura_economica.json y extraer labels
    estructura_path = Path(settings.BASE_DIR) / 'accounts' / 'static' / 'data' / 'estructura_economica.json'
    with open(estructura_path, encoding='utf-8') as f:
        estructura = json.load(f)
    macrosector_labels = {v['value']: v['label'] for v in estructura['macrosector_dict'].values()}
    sectorial_labels = {v['value']: v['label'] for v in estructura['sectorial_dict'].values()}

    return render(request, 'establecimientos/perfil_establecimiento.html', {
        'establecimiento': establecimiento,
        'ofertas_residuo': ofertas_residuo,
        'demandas_residuo': demandas_residuo,
        'macrosector_labels': macrosector_labels,
        'sectorial_labels': sectorial_labels,
    })


@login_required
def crear_establecimiento(request, empresa_pk):
    empresa = get_object_or_404(EmpresaProfile, pk=empresa_pk, user=request.user)
    if request.method == 'POST':
        form = EstablecimientoForm(request.POST)
        if form.is_valid():
            establecimiento = form.save(commit=False)
            establecimiento.empresa = empresa
            establecimiento.save()
            messages.success(request, 'Sus datos se han guardado con exito.')
            return redirect('usuarios:perfil_empresa', pk=empresa.pk)
    else:
        form = EstablecimientoForm()
    return render(request, 'establecimientos/crear_establecimiento.html', {
        'form': form,
        'empresa_id': empresa.pk,
        'empresa': empresa,
    })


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
    return render(request, 'establecimientos/editar_establecimiento.html', {
        'form': form,
        'establecimiento': establecimiento,
    })


@login_required
def eliminar_establecimiento(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, id=establecimiento_id, empresa__user=request.user)
    empresa_pk = establecimiento.empresa.pk
    if request.method == 'POST':
        nombre = establecimiento.nombre_establecimiento
        establecimiento.delete()
        messages.success(request, f'Establecimiento "{nombre}" eliminado exitosamente.')
        return redirect('usuarios:perfil_empresa', pk=empresa_pk)
    return render(request, 'establecimientos/eliminar_establecimiento.html', {
        'establecimiento': establecimiento,
    })


# =============================================
# PERFILES ESTRUCTURALES
# =============================================

class PerfilSectorialCreateView(CreateView):
    template_name = "accounts/perfil_sectorial_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.perfil = self.kwargs['perfil']
        self.establecimiento_id = self.kwargs['establecimiento_id']
        ModelClass, FormClass = PERFIL_FORM_MAP[self.perfil]
        self.model = ModelClass
        self.form_class = FormClass
        if ModelClass.objects.filter(establecimiento_id=self.establecimiento_id).exists():
            return redirect('usuarios:perfil_sectorial_detail', perfil=self.perfil, establecimiento_id=self.establecimiento_id)
        return super().dispatch(request, *args, **kwargs)

    def get_form_class(self):
        return PERFIL_FORM_MAP[self.kwargs['perfil']][1]

    def form_valid(self, form):
        form.instance.establecimiento_id = self.kwargs['establecimiento_id']
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('usuarios:perfil_sectorial_detail', kwargs={
            'perfil': self.kwargs['perfil'],
            'establecimiento_id': self.object.establecimiento_id,
        })


class PerfilSectorialDetailView(DetailView):
    template_name = "accounts/perfil_sectorial_detail.html"

    def get_object(self):
        perfil = self.kwargs['perfil']
        establecimiento_id = self.kwargs['establecimiento_id']
        ModelClass, _ = PERFIL_FORM_MAP[perfil]
        return ModelClass.objects.get(establecimiento_id=establecimiento_id)





class PerfilAgricolaCreateView(CreateView):
    model = PerfilAgricola
    form_class = PerfilAgricolaForm
    template_name = "accounts/perfil_agricola_form.html"

    def dispatch(self, request, *args, **kwargs):
        establecimiento_id = kwargs.get('establecimiento_id')
        if PerfilAgricola.objects.filter(establecimiento_id=establecimiento_id).exists():
            messages.info(request, "Ya existe un perfil agricola para este establecimiento.")
            return redirect('usuarios:perfil_agricola_detail', establecimiento_id=establecimiento_id)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.establecimiento_id = self.kwargs.get('establecimiento_id')
        messages.success(self.request, "Perfil agricola guardado correctamente.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('usuarios:perfil_agricola_detail', kwargs={
            'establecimiento_id': self.object.establecimiento_id,
        })


class PerfilAgricolaDetailView(DetailView):
    model = PerfilAgricola
    template_name = "accounts/perfil_agricola_detail.html"

    def get_object(self):
        establecimiento_id = self.kwargs.get('establecimiento_id')
        return PerfilAgricola.objects.get(establecimiento_id=establecimiento_id)


def perfil_sectorial_edit(request, establecimiento_id, perfil):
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
            return redirect('usuarios:perfil_sectorial', establecimiento_id=establecimiento.id, perfil=perfil)
    else:
        form = FormClass(instance=instance)
    return render(request, 'accounts/perfil_sectorial_form.html', {
        'form': form,
        'perfil': perfil,
        'establecimiento': establecimiento,
    })


def perfil_sectorial_delete(request, establecimiento_id, perfil):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    ModelClass, _ = PERFIL_FORM_MAP[perfil]
    instance = getattr(establecimiento, f'{perfil.lower()}', None)
    if instance:
        instance.delete()
        messages.success(request, f'{perfil} eliminado.')
    return redirect('usuarios:perfil_sectorial', establecimiento_id=establecimiento.id, perfil=perfil)


# =============================================
# PRODUCCION ANUAL
# =============================================

@login_required
def produccion_anual_list(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    producciones = establecimiento.producciones_anuales.all()
    return render(request, 'accounts/produccion_anual_list.html', {
        'establecimiento': establecimiento,
        'producciones': producciones,
    })


@login_required
def produccion_anual_create(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    if request.method == 'POST':
        form = ProduccionAnualEstablecimientoForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.establecimiento = establecimiento
            obj.save()
            messages.success(request, 'Produccion anual registrada.')
            return redirect('usuarios:produccion_anual_list', establecimiento_id=establecimiento.id)
    else:
        form = ProduccionAnualEstablecimientoForm()
    return render(request, 'accounts/produccion_anual_form.html', {
        'form': form,
        'establecimiento': establecimiento,
    })


@login_required
def produccion_anual_edit(request, establecimiento_id, pk):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    obj = get_object_or_404(ProduccionAnualEstablecimiento, pk=pk, establecimiento=establecimiento)
    if request.method == 'POST':
        form = ProduccionAnualEstablecimientoForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Produccion anual actualizada.')
            return redirect('usuarios:produccion_anual_list', establecimiento_id=establecimiento.id)
    else:
        form = ProduccionAnualEstablecimientoForm(instance=obj)
    return render(request, 'accounts/produccion_anual_form.html', {
        'form': form,
        'establecimiento': establecimiento,
    })


@login_required
def produccion_anual_delete(request, establecimiento_id, pk):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    obj = get_object_or_404(ProduccionAnualEstablecimiento, pk=pk, establecimiento=establecimiento)
    obj.delete()
    messages.success(request, 'Produccion anual eliminada.')
    return redirect('usuarios:produccion_anual_list', establecimiento_id=establecimiento.id)


# =============================================
# WIZARD CAMPANIA AGRICOLA (7 pasos)
# =============================================

def campania_agricola_wizard(request):
    paso = int(request.GET.get('paso', 1))
    context = {'paso': paso}

    # Paso 1: Datos de campania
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

    # Paso 2: Actividad y especies (dinamico desde JSON)
    if paso == 2:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        especies_json_path = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', 'especies_por_actividad.json')
        with open(especies_json_path, encoding='utf-8') as f:
            especies_data = json.load(f)
        actividades = [(k, v['nombre']) for k, v in especies_data.items() if k != 'default']
        if request.method == 'POST':
            actividad = request.POST.get('actividad_codigo')
            especies = request.POST.getlist('especies')
            campania.actividad_codigo = actividad
            campania.save()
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
        for especie in especies:
            temp = especie.temporalidades.first()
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
        labores_json_path = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', 'labores_por_actividad.json')
        with open(labores_json_path, encoding='utf-8') as f:
            labores_data = json.load(f)
        actividad = campania.actividad_codigo
        labores_opciones = labores_data.get(actividad, {}).get('labores', [])
        if request.method == 'POST':
            labores_seleccionadas = request.POST.getlist('labores')
            campania.labores.all().delete()
            for labor in labores_opciones:
                if labor['codigo'] in labores_seleccionadas:
                    CampaniaLabor.objects.create(
                        campania=campania,
                        labor_codigo=labor['codigo'],
                        labor_nombre=labor['nombre']
                    )
            return redirect(f'?paso=6&campania_id={campania.id}')
        labores_actuales = set(campania.labores.values_list('labor_codigo', flat=True))
        context.update({
            'campania': campania,
            'labores_opciones': labores_opciones,
            'labores_actuales': labores_actuales,
        })
        return render(request, 'accounts/campania_agricola/paso5_labores.html', context)

    # Paso 6: Residuos por labor
    if paso == 6:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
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
            campania.residuos.all().delete()
            for labor in labores:
                residuos = matriz_data.get(actividad, {}).get(labor.labor_codigo, [])
                for residuo in residuos:
                    codigo = residuo['codigo']
                    generado = request.POST.get(f'generado_{labor.labor_codigo}_{codigo}') == 'on'
                    if generado:
                        CampaniaResiduo.objects.create(
                            campania=campania,
                            labor_codigo=labor.labor_codigo,
                            residuo_codigo=codigo,
                            residuo_nombre=residuo['nombre'],
                            generado=generado,
                            cantidad=request.POST.get(f'cantidad_{labor.labor_codigo}_{codigo}') or None,
                            unidad=request.POST.get(f'unidad_{labor.labor_codigo}_{codigo}') or '',
                            periodicidad=request.POST.get(f'periodicidad_{labor.labor_codigo}_{codigo}') or '',
                            metodo_estimacion=request.POST.get(f'metodo_estimacion_{labor.labor_codigo}_{codigo}') or '',
                            ler_codigo=request.POST.get(f'ler_codigo_{labor.labor_codigo}_{codigo}') or '',
                            ler_descripcion=request.POST.get(f'ler_descripcion_{labor.labor_codigo}_{codigo}') or '',
                        )
            return redirect(f'?paso=7&campania_id={campania.id}')
        context.update({'campania': campania, 'residuos_por_labor': residuos_por_labor})
        return render(request, 'accounts/campania_agricola/paso6_residuos.html', context)

    # Paso 7: Resumen
    if paso == 7:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        context.update({'campania': campania})
        return render(request, 'accounts/campania_agricola/paso7_resumen.html', context)


@require_http_methods(["GET", "POST"])
def perfil_sectorial_view(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    sectorial = (establecimiento.sectorial or '').lower()
    schema = get_schema_por_sectorial(sectorial)
    if not schema:
        return render(request, "accounts/perfil_sectorial_no_schema.html", {"sectorial": sectorial, "establecimiento": establecimiento})

    try:
        perfil = PerfilSectorial.objects.get(establecimiento=establecimiento)
    except PerfilSectorial.DoesNotExist:
        perfil = None

    if request.method == "POST":
        # Agrupar datos por sección (según schema)
        data = {}
        for section in schema["sections"]:
            section_key = section.get("key") or section["name"].lower().replace(" ", "_")
            section_data = {}
            for field in section["fields"]:
                fname = field["name"]
                if field["type"] == "multiselect":
                    value = request.POST.getlist(fname)
                elif field["type"] == "checkbox":
                    value = request.POST.get(fname) == "on"
                else:
                    value = request.POST.get(fname)
                section_data[fname] = value
            data[section_key] = section_data
        # Validar sectorial coherente
        if establecimiento.sectorial and establecimiento.sectorial.lower() != sectorial:
            return render(request, "accounts/perfil_sectorial_error.html", {"msg": "Sectorial inconsistente", "establecimiento": establecimiento})
        perfil, _ = PerfilSectorial.objects.update_or_create(
            establecimiento=establecimiento,
            defaults={"sectorial": sectorial, "data": data}
        )
        return redirect(reverse("usuarios:perfil_sectorial", args=[establecimiento.id]))

    initial = perfil.data if perfil else {}
    return render(request, "accounts/perfil_sectorial.html", {
        "establecimiento": establecimiento,
        "schema": schema,
        "sectorial": sectorial,
        "perfil": perfil,
        "initial": initial,
        "establecimiento_id": establecimiento.id,
    })


@login_required
def campana_sectorial_view(request, establecimiento_id, campana_id=None):
    from .sectorial_schemas import CAMPANA_SCHEMAS
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    sectorial_real = establecimiento.sectorial
    # Aliasing: usa la misma lógica que perfil sectorial
    alias = {
        # Agrícola
        "cultivo_plantas_no_perennes": "agricultura",
        "cultivo_plantas_perennes": "agricultura",
        "propagacion_plantas": "agricultura",
        "cultivo_productos_agricolas_con_ganaderia": "agricultura",
        "apoyo_agricultura_ganaderia_poscosecha": "agricultura",
        # Forestal
        "silvicultura_otras_actividades_forestales": "silvicultura",
        "extraccion_madera": "silvicultura",
        "recoleccion_productos_forestales_no_madera": "silvicultura",
        "servicios_apoyo_silvicultura": "silvicultura",
        # Otros sectores pueden agregarse aquí
    }
    schema_base = alias.get(sectorial_real, sectorial_real)
    schema = CAMPANA_SCHEMAS.get(schema_base)
    if not schema:
        return render(request, "accounts/campana_sectorial_no_schema.html", {"sectorial": sectorial_real, "establecimiento": establecimiento})

    # Cargar especies/cultivos agrícolas si corresponde
    especies_cultivos = None
    if schema_base == "agricultura":
        especies_path = os.path.join(settings.BASE_DIR, "accounts", "static", "data", "especies_cultivos_agricolas.json")
        with open(especies_path, encoding="utf-8") as f:
            especies_cultivos = json.load(f)

    # Cargar labores por actividad para temporalidad
    labores_actividad = None
    labores_path = os.path.join(settings.BASE_DIR, "accounts", "static", "data", "labores_por_actividad.json")
    if os.path.exists(labores_path):
        with open(labores_path, encoding="utf-8") as f:
            labores_actividad = json.load(f)

    # Cargar matriz de residuos (todos los sectores)
    matriz_residuos = None
    matriz_residuos_path = os.path.join(settings.BASE_DIR, "accounts", "static", "data", "matriz_residuos.json")
    if os.path.exists(matriz_residuos_path):
        with open(matriz_residuos_path, encoding="utf-8") as f:
            matriz_residuos = json.load(f)

    initial = {}
    residuos_labores_marcadas = None
    if request.method == "POST":
        data = {}
        labores_marcadas = set()
        for section in schema["sections"]:
            section_key = section.get("key") or section["name"].lower().replace(" ", "_")
            section_data = {}
            if section_key == "temporalidad":
                # Campos propios del schema
                for field in section["fields"]:
                    fname = field["name"]
                    if field["type"] == "multiselect":
                        section_data[fname] = request.POST.getlist(fname)
                    elif field["type"] == "checkbox":
                        v = request.POST.get(fname)
                        section_data[fname] = True if v == "True" else False if v == "False" else None
                    else:
                        section_data[fname] = request.POST.get(fname)
                # Labores productivas por mes
                if labores_actividad:
                    temporalidad_labores = {}
                    for categoria_key, categoria in labores_actividad.items():
                        for labor in categoria["labores"]:
                            labor_id = f"{categoria_key}__{labor['codigo']}"
                            meses = []
                            for mes in ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]:
                                field_name = f"labor_{categoria_key}_{labor['codigo']}_{mes}"
                                if request.POST.get(field_name):
                                    meses.append(mes)
                            if meses:
                                temporalidad_labores[labor_id] = meses
                                labores_marcadas.add((categoria_key, labor['codigo']))
                    section_data["temporalidad_labores"] = temporalidad_labores
            # --- Sección Residuos (campos schema + tarjetas matriz) ---
            elif section_key == "residuos":
                # Campos propios del schema
                for field in section["fields"]:
                    fname = field["name"]
                    if field["type"] == "multiselect":
                        section_data[fname] = request.POST.getlist(fname)
                    elif field["type"] == "checkbox":
                        v = request.POST.get(fname)
                        section_data[fname] = True if v == "True" else False if v == "False" else None
                    else:
                        section_data[fname] = request.POST.get(fname)
                # Tarjetas de residuos por sector/labor
                if matriz_residuos:
                    residuos_seleccion = {}
                    for sector_key, actividades in matriz_residuos.items():
                        for labor_key, residuos in actividades.items():
                            for residuo in residuos:
                                field_name = f"residuo_{sector_key}_{labor_key}_{residuo['codigo']}"
                                valor = request.POST.get(field_name)
                                if valor:
                                    residuos_seleccion.setdefault(sector_key, {}).setdefault(labor_key, {})[residuo["codigo"]] = valor
                    section_data["matriz_residuos"] = residuos_seleccion

            # --- Secciones genéricas ---
            else:
                for field in section["fields"]:
                    fname = field["name"]
                    if field["type"] == "multiselect":
                        value = request.POST.getlist(fname)
                    elif field["type"] == "checkbox":
                        v = request.POST.get(fname)
                        value = True if v == "True" else False if v == "False" else None
                    else:
                        value = request.POST.get(fname)
                    section_data[fname] = value

            data[section_key] = section_data
        # Filtrar residuos a mostrar según labores marcadas
        if matriz_residuos and labores_marcadas:
            residuos_labores_marcadas = {}
            for sector_key, actividades in matriz_residuos.items():
                for labor_key, residuos in actividades.items():
                    if (sector_key, labor_key) in labores_marcadas:
                        residuos_labores_marcadas.setdefault(sector_key, {})[labor_key] = residuos
        # Aquí guardarías la campaña (crear/actualizar)
        # Redirige al perfil del establecimiento
        return redirect(reverse("usuarios:detalle_establecimiento", args=[establecimiento.id]))
    # GET: Renderizar formulario
    return render(request, "accounts/campana_sectorial.html", {
        "establecimiento": establecimiento,
        "schema": schema,
        "especies_cultivos": especies_cultivos,
        "labores_actividad": labores_actividad,
        "matriz_residuos": matriz_residuos,
        "residuos_labores_marcadas": residuos_labores_marcadas,
        "initial": initial,
        "return_url": reverse("usuarios:detalle_establecimiento", args=[establecimiento.id]),
    })


# =============================================
# CRUD CAMPAÑA AGRICOLA
# =============================================

def campania_agricola_wizard(request):
    paso = int(request.GET.get('paso', 1))
    context = {'paso': paso}

    # Paso 1: Datos de campania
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

    # Paso 2: Actividad y especies (dinamico desde JSON)
    if paso == 2:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        especies_json_path = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', 'especies_por_actividad.json')
        with open(especies_json_path, encoding='utf-8') as f:
            especies_data = json.load(f)
        actividades = [(k, v['nombre']) for k, v in especies_data.items() if k != 'default']
        if request.method == 'POST':
            actividad = request.POST.get('actividad_codigo')
            especies = request.POST.getlist('especies')
            campania.actividad_codigo = actividad
            campania.save()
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
        for especie in especies:
            temp = especie.temporalidades.first()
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
        labores_json_path = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', 'labores_por_actividad.json')
        with open(labores_json_path, encoding='utf-8') as f:
            labores_data = json.load(f)
        actividad = campania.actividad_codigo
        labores_opciones = labores_data.get(actividad, {}).get('labores', [])
        if request.method == 'POST':
            labores_seleccionadas = request.POST.getlist('labores')
            campania.labores.all().delete()
            for labor in labores_opciones:
                if labor['codigo'] in labores_seleccionadas:
                    CampaniaLabor.objects.create(
                        campania=campania,
                        labor_codigo=labor['codigo'],
                        labor_nombre=labor['nombre']
                    )
            return redirect(f'?paso=6&campania_id={campania.id}')
        labores_actuales = set(campania.labores.values_list('labor_codigo', flat=True))
        context.update({
            'campania': campania,
            'labores_opciones': labores_opciones,
            'labores_actuales': labores_actuales,
        })
        return render(request, 'accounts/campania_agricola/paso5_labores.html', context)

    # Paso 6: Residuos por labor
    if paso == 6:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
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
            campania.residuos.all().delete()
            for labor in labores:
                residuos = matriz_data.get(actividad, {}).get(labor.labor_codigo, [])
                for residuo in residuos:
                    codigo = residuo['codigo']
                    generado = request.POST.get(f'generado_{labor.labor_codigo}_{codigo}') == 'on'
                    if generado:
                        CampaniaResiduo.objects.create(
                            campania=campania,
                            labor_codigo=labor.labor_codigo,
                            residuo_codigo=codigo,
                            residuo_nombre=residuo['nombre'],
                            generado=generado,
                            cantidad=request.POST.get(f'cantidad_{labor.labor_codigo}_{codigo}') or None,
                            unidad=request.POST.get(f'unidad_{labor.labor_codigo}_{codigo}') or '',
                            periodicidad=request.POST.get(f'periodicidad_{labor.labor_codigo}_{codigo}') or '',
                            metodo_estimacion=request.POST.get(f'metodo_estimacion_{labor.labor_codigo}_{codigo}') or '',
                            ler_codigo=request.POST.get(f'ler_codigo_{labor.labor_codigo}_{codigo}') or '',
                            ler_descripcion=request.POST.get(f'ler_descripcion_{labor.labor_codigo}_{codigo}') or '',
                        )
            return redirect(f'?paso=7&campania_id={campania.id}')
        context.update({'campania': campania, 'residuos_por_labor': residuos_por_labor})
        return render(request, 'accounts/campania_agricola/paso6_residuos.html', context)

    # Paso 7: Resumen
    if paso == 7:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        context.update({'campania': campania})
        return render(request, 'accounts/campania_agricola/paso7_resumen.html', context)


@require_http_methods(["GET", "POST"])
def perfil_sectorial_view(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    sectorial = (establecimiento.sectorial or '').lower()
    schema = get_schema_por_sectorial(sectorial)
    if not schema:
        return render(request, "accounts/perfil_sectorial_no_schema.html", {"sectorial": sectorial, "establecimiento": establecimiento})

    try:
        perfil = PerfilSectorial.objects.get(establecimiento=establecimiento)
    except PerfilSectorial.DoesNotExist:
        perfil = None

    if request.method == "POST":
        # Agrupar datos por sección (según schema)
        data = {}
        for section in schema["sections"]:
            section_key = section.get("key") or section["name"].lower().replace(" ", "_")
            section_data = {}
            for field in section["fields"]:
                fname = field["name"]
                if field["type"] == "multiselect":
                    value = request.POST.getlist(fname)
                elif field["type"] == "checkbox":
                    value = request.POST.get(fname) == "on"
                else:
                    value = request.POST.get(fname)
                section_data[fname] = value
            data[section_key] = section_data
        # Validar sectorial coherente
        if establecimiento.sectorial and establecimiento.sectorial.lower() != sectorial:
            return render(request, "accounts/perfil_sectorial_error.html", {"msg": "Sectorial inconsistente", "establecimiento": establecimiento})
        perfil, _ = PerfilSectorial.objects.update_or_create(
            establecimiento=establecimiento,
            defaults={"sectorial": sectorial, "data": data}
        )
        return redirect(reverse("usuarios:perfil_sectorial", args=[establecimiento.id]))

    initial = perfil.data if perfil else {}
    return render(request, "accounts/perfil_sectorial.html", {
        "establecimiento": establecimiento,
        "schema": schema,
        "sectorial": sectorial,
        "perfil": perfil,
        "initial": initial,
        "establecimiento_id": establecimiento.id,
    })


# =============================================
# CRUD CAMPAÑA AGRICOLA
# =============================================

def campania_agricola_wizard(request):
    paso = int(request.GET.get('paso', 1))
    context = {'paso': paso}

    # Paso 1: Datos de campania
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

    # Paso 2: Actividad y especies (dinamico desde JSON)
    if paso == 2:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        especies_json_path = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', 'especies_por_actividad.json')
        with open(especies_json_path, encoding='utf-8') as f:
            especies_data = json.load(f)
        actividades = [(k, v['nombre']) for k, v in especies_data.items() if k != 'default']
        if request.method == 'POST':
            actividad = request.POST.get('actividad_codigo')
            especies = request.POST.getlist('especies')
            campania.actividad_codigo = actividad
            campania.save()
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
        for especie in especies:
            temp = especie.temporalidades.first()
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
        labores_json_path = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', 'labores_por_actividad.json')
        with open(labores_json_path, encoding='utf-8') as f:
            labores_data = json.load(f)
        actividad = campania.actividad_codigo
        labores_opciones = labores_data.get(actividad, {}).get('labores', [])
        if request.method == 'POST':
            labores_seleccionadas = request.POST.getlist('labores')
            campania.labores.all().delete()
            for labor in labores_opciones:
                if labor['codigo'] in labores_seleccionadas:
                    CampaniaLabor.objects.create(
                        campania=campania,
                        labor_codigo=labor['codigo'],
                        labor_nombre=labor['nombre']
                    )
            return redirect(f'?paso=6&campania_id={campania.id}')
        labores_actuales = set(campania.labores.values_list('labor_codigo', flat=True))
        context.update({
            'campania': campania,
            'labores_opciones': labores_opciones,
            'labores_actuales': labores_actuales,
        })
        return render(request, 'accounts/campania_agricola/paso5_labores.html', context)

    # Paso 6: Residuos por labor
    if paso == 6:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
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
            campania.residuos.all().delete()
            for labor in labores:
                residuos = matriz_data.get(actividad, {}).get(labor.labor_codigo, [])
                for residuo in residuos:
                    codigo = residuo['codigo']
                    generado = request.POST.get(f'generado_{labor.labor_codigo}_{codigo}') == 'on'
                    if generado:
                        CampaniaResiduo.objects.create(
                            campania=campania,
                            labor_codigo=labor.labor_codigo,
                            residuo_codigo=codigo,
                            residuo_nombre=residuo['nombre'],
                            generado=generado,
                            cantidad=request.POST.get(f'cantidad_{labor.labor_codigo}_{codigo}') or None,
                            unidad=request.POST.get(f'unidad_{labor.labor_codigo}_{codigo}') or '',
                            periodicidad=request.POST.get(f'periodicidad_{labor.labor_codigo}_{codigo}') or '',
                            metodo_estimacion=request.POST.get(f'metodo_estimacion_{labor.labor_codigo}_{codigo}') or '',
                            ler_codigo=request.POST.get(f'ler_codigo_{labor.labor_codigo}_{codigo}') or '',
                            ler_descripcion=request.POST.get(f'ler_descripcion_{labor.labor_codigo}_{codigo}') or '',
                        )
            return redirect(f'?paso=7&campania_id={campania.id}')
        context.update({'campania': campania, 'residuos_por_labor': residuos_por_labor})
        return render(request, 'accounts/campania_agricola/paso6_residuos.html', context)

    # Paso 7: Resumen
    if paso == 7:
        campania_id = request.GET.get('campania_id')
        campania = CampaniaAgricola.objects.get(id=campania_id)
        context.update({'campania': campania})
        return render(request, 'accounts/campania_agricola/paso7_resumen.html', context)


@require_http_methods(["GET", "POST"])
def perfil_sectorial_view(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_id)
    sectorial = (establecimiento.sectorial or '').lower()
    schema = get_schema_por_sectorial(sectorial)
    if not schema:
        return render(request, "accounts/perfil_sectorial_no_schema.html", {"sectorial": sectorial, "establecimiento": establecimiento})

    try:
        perfil = PerfilSectorial.objects.get(establecimiento=establecimiento)
    except PerfilSectorial.DoesNotExist:
        perfil = None

    if request.method == "POST":
        # Agrupar datos por sección (según schema)
        data = {}
        for section in schema["sections"]:
            section_key = section.get("key") or section["name"].lower().replace(" ", "_")
            section_data = {}
            for field in section["fields"]:
                fname = field["name"]
                if field["type"] == "multiselect":
                    value = request.POST.getlist(fname)
                elif field["type"] == "checkbox":
                    value = request.POST.get(fname) == "on"
                else:
                    value = request.POST.get(fname)
                section_data[fname] = value
            data[section_key] = section_data
        # Validar sectorial coherente
        if establecimiento.sectorial and establecimiento.sectorial.lower() != sectorial:
            return render(request, "accounts/perfil_sectorial_error.html", {"msg": "Sectorial inconsistente", "establecimiento": establecimiento})
        perfil, _ = PerfilSectorial.objects.update_or_create(
            establecimiento=establecimiento,
            defaults={"sectorial": sectorial, "data": data}
        )
        return redirect(reverse("usuarios:perfil_sectorial", args=[establecimiento.id]))

    initial = perfil.data if perfil else {}
    return render(request, "accounts/perfil_sectorial.html", {
        "establecimiento": establecimiento,
        "schema": schema,
        "sectorial": sectorial,
        "perfil": perfil,
        "initial": initial,
        "establecimiento_id": establecimiento.id,
    })
