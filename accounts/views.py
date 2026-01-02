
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
    return render(request, 'establecimientos/lista_establecimientos.html', {'establecimientos': establecimientos})




# DETALLE DE ESTABLECIMIENTO (por id)
@login_required
def detalle_establecimiento(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, id=establecimiento_id, empresa__user=request.user)
    return render(request, 'establecimientos/detalle_establecimiento.html', {'establecimiento': establecimiento})




# CREAR ESTABLECIMIENTO
@login_required
def crear_establecimiento(request):
    empresa = get_object_or_404(EmpresaProfile, user=request.user)
    if request.method == 'POST':
        form = EstablecimientoForm(request.POST)
        if form.is_valid():
            establecimiento = form.save(commit=False)
            establecimiento.empresa = empresa
            establecimiento.save()
            return redirect('usuarios:lista_establecimientos')
    else:
        form = EstablecimientoForm()
    return render(request, 'establecimientos/crear_establecimiento.html', {'form': form})




# EDITAR ESTABLECIMIENTO
@login_required
def editar_establecimiento(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, id=establecimiento_id, empresa__user=request.user)
    if request.method == 'POST':
        form = EstablecimientoForm(request.POST, instance=establecimiento)
        if form.is_valid():
            form.save()
            return redirect('usuarios:lista_establecimientos')
    else:
        form = EstablecimientoForm(instance=establecimiento)
    return render(request, 'establecimientos/editar_establecimiento.html', {'form': form, 'establecimiento': establecimiento})




# ELIMINAR ESTABLECIMIENTO
@login_required
def eliminar_establecimiento(request, establecimiento_id):
    establecimiento = get_object_or_404(Establecimiento, id=establecimiento_id, empresa__user=request.user)
    if request.method == 'POST':
        establecimiento.delete()
        return redirect('usuarios:lista_establecimientos')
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
                EmpresaProfile.objects.create(
                    user=user,
                    empresa=request.POST.get('empresa', ''),
                    rol=request.POST.get('rol', ''),
                    rol_otro=request.POST.get('rol_otro', ''),
                    macrosector=request.POST.get('macrosector', ''),
                    nombre=user.first_name or request.POST.get('first_name', ''),
                    apellido=user.last_name or request.POST.get('last_name', ''),
                    correo=user.email or request.POST.get('email', ''),
                    region=request.POST.get('region_empresa', ''),
                    provincia=request.POST.get('provincia_empresa', ''),
                    comuna=request.POST.get('comuna_empresa', ''),
                    calle_numero=request.POST.get('calle_numero_empresa', ''),
                )
                return redirect('usuarios:perfil_empresa')

            return redirect('usuarios:login')
    else:
        form = UserRegisterForm()

    return render(request, 'usuario/crear_usuario.html', {'form': form})




# LISTA DE EMPRESAS
@login_required
def lista_empresas(request):
    empresas = EmpresaProfile.objects.all()
    return render(request, 'empresas/lista_empresas.html', {'empresas': empresas})




# DETALLE DE EMPRESA (por id)
@login_required
def empresa_detail(request, empresa_id):
    empresa = get_object_or_404(EmpresaProfile, id=empresa_id)
    establecimientos = empresa.establecimientos.all()
    return render(request, 'empresas/detalle_empresa.html', {'empresa': empresa, 'establecimientos': establecimientos})




# ELIMINAR EMPRESA
@login_required
def eliminar_empresa(request):
    empresa = get_object_or_404(EmpresaProfile, user=request.user)
    if request.method == 'POST':
        empresa.delete()
        return redirect('usuarios:logout')
    return render(request, 'empresas/eliminar_empresa.html', {'empresa': empresa})





# Registro de empresa (solo datos de empresa y contacto)
@login_required
def crear_empresa(request):
    try:
        empresa = request.user.empresa_profile
        return redirect('usuarios:perfil_empresa')
    except EmpresaProfile.DoesNotExist:
        pass
    if request.method == 'POST':
        form = EmpresaForm(request.POST)
        if form.is_valid():
            empresa = form.save(commit=False)
            empresa.user = request.user
            # Guardar rol y rol_otro
            empresa.rol = form.cleaned_data.get('rol')
            empresa.rol_otro = form.cleaned_data.get('rol_otro') if form.cleaned_data.get('rol') == 'Otro' else ''
            empresa.macrosector = form.cleaned_data.get('macrosector')
            empresa.save()
            return redirect('usuarios:perfil_empresa')
    else:
        form = EmpresaForm()
    return render(request, 'empresas/crear_empresa.html', {'form': form})




# Perfil de empresa (ahora usa detalle_empresa.html)
@login_required
def perfil_empresa(request):
    empresa = get_object_or_404(EmpresaProfile, user=request.user)
    establecimientos = empresa.establecimientos.all()
    return render(request, 'empresas/detalle_empresa.html', {'empresa': empresa, 'establecimientos': establecimientos})


# Login
def login_usuario(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('usuarios:perfil_empresa')
        else:
            messages.error(request, 'Credenciales incorrectas.')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

# Logout
@login_required
def logout_usuario(request):
    logout(request)
    return redirect('usuarios:login')



# Edición de perfil de empresa
@login_required
def editar_empresa(request):
    empresa = get_object_or_404(EmpresaProfile, user=request.user)
    if request.method == 'POST':
        form = EmpresaForm(request.POST, instance=empresa)
        if form.is_valid():
            form.save()
            return redirect('usuarios:perfil_empresa')
    else:
        form = EmpresaForm(instance=empresa)
    return render(request, 'empresas/editar_empresa.html', {'form': form})


# --- CRUD USUARIO ---
from django.contrib.auth import update_session_auth_hash

# Ver perfil de usuario
@login_required
def perfil_usuario(request):
    return render(request, 'usuario/perfil_usuario.html', {'user': request.user})

# Editar usuario
@login_required
def editar_usuario(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.user != user:
        return redirect('usuarios:perfil_usuario')
    if request.method == 'POST':
        form = UserChangeForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('usuarios:perfil_usuario')
    else:
        form = UserChangeForm(instance=user)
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
