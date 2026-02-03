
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
        tipo_usuario = request.POST.get('tipo_usuario')

        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data.get('email', '')
            user.first_name = form.cleaned_data.get('first_name', '')
            user.last_name = form.cleaned_data.get('last_name', '')
            user.save()
            login(request, user)

            if tipo_usuario == 'juridica':
                contacto_mismo = request.POST.get('empresa_contacto_mismo', None)
                telefono_usuario = request.POST.get('telefono', '')
                
                # Parsear actividades económicas (arrays JSON)
                import json
                actividades_economicas = request.POST.get('actividades_economicas', '[]')
                actividad_economica_codigos = request.POST.get('actividad_economica_codigos', '[]')
                try:
                    actividades_list = json.loads(actividades_economicas) if actividades_economicas else []
                    codigos_list = json.loads(actividad_economica_codigos) if actividad_economica_codigos else []
                except json.JSONDecodeError:
                    actividades_list = []
                    codigos_list = []
                
                if contacto_mismo:
                    # Usar datos de usuario
                    empresa_contacto_nombre = user.first_name or request.POST.get('first_name', '')
                    empresa_contacto_apellido = user.last_name or request.POST.get('last_name', '')
                    empresa_contacto_email = user.email or request.POST.get('email', '')
                    empresa_contacto_telefono = telefono_usuario
                else:
                    empresa_contacto_nombre = request.POST.get('empresa_contacto_nombre', '')
                    empresa_contacto_apellido = request.POST.get('empresa_contacto_apellido', '')
                    empresa_contacto_email = request.POST.get('empresa_contacto_email', '')
                    empresa_contacto_telefono = request.POST.get('empresa_contacto_telefono', '')
                empresa = EmpresaProfile.objects.create(
                    user=user,
                    empresa=request.POST.get('empresa', ''),
                    rol=request.POST.get('rol', ''),
                    rol_otro=request.POST.get('rol_otro', ''),
                    macrosector=request.POST.get('macrosector', ''),
                    actividades_economicas=actividades_list,
                    actividad_economica_codigos=codigos_list,
                    nombre=user.first_name or request.POST.get('first_name', ''),
                    apellido=user.last_name or request.POST.get('last_name', ''),
                    telefono=telefono_usuario,
                    correo=user.email or request.POST.get('email', ''),
                    empresa_contacto_nombre=empresa_contacto_nombre,
                    empresa_contacto_apellido=empresa_contacto_apellido,
                    empresa_contacto_email=empresa_contacto_email,
                    empresa_contacto_telefono=empresa_contacto_telefono,
                    region=request.POST.get('region_empresa', ''),
                    provincia=request.POST.get('provincia_empresa', ''),
                    comuna=request.POST.get('comuna_empresa', ''),
                    calle_numero=request.POST.get('calle_numero_empresa', ''),
                )
                # Crear el primer establecimiento automáticamente
                from .models import Establecimiento
                Establecimiento.objects.create(
                    empresa=empresa,
                    nombre_establecimiento=request.POST.get('empresa', ''),
                    direccion=request.POST.get('calle_numero_empresa', ''),
                    comuna=request.POST.get('comuna_empresa', ''),
                    region=request.POST.get('region_empresa', ''),
                    provincia=request.POST.get('provincia_empresa', ''),
                    tipo_establecimiento='casa_matriz',
                )
                return redirect('usuarios:perfil_empresa', pk=empresa.pk)

            return redirect('usuarios:login')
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
                empresa.rol_otro = form.cleaned_data.get('rol_otro') if form.cleaned_data.get('rol') == 'otro' else ''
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


