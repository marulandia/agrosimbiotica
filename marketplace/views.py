
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

@login_required
def editar_demanda(request, pk):
	demanda = get_object_or_404(DemandaResiduo, pk=pk)
	empresas = request.user.empresa_profiles.all()
	if demanda.empresa not in empresas:
		return HttpResponseForbidden("No tienes permiso para editar esta demanda.")
	if request.method == 'POST':
		form = DemandaResiduoForm(request.POST, instance=demanda, empresa=demanda.empresa)
		if form.is_valid():
			form.save()
			return redirect('marketplace:lista_demandas')
	else:
		form = DemandaResiduoForm(instance=demanda, empresa=demanda.empresa)
	return render(request, 'editar_demanda.html', {'form': form, 'demanda': demanda})

# Vista para editar oferta
@login_required
def editar_oferta(request, pk):
    oferta = get_object_or_404(OfertaResiduo, pk=pk)
    empresas = request.user.empresa_profiles.all()
    if oferta.empresa not in empresas:
        return HttpResponseForbidden("No tienes permiso para editar esta oferta.")
    if request.method == 'POST':
        form = OfertaResiduoForm(request.POST, instance=oferta, empresa=oferta.empresa)
        if form.is_valid():
            form.save()
            return redirect('marketplace:lista_ofertas')
    else:
        form = OfertaResiduoForm(instance=oferta, empresa=oferta.empresa)
    return render(request, 'editar_oferta.html', {'form': form, 'oferta': oferta})

from .models import OfertaResiduo, DemandaResiduo
from .forms import OfertaResiduoForm, DemandaResiduoForm


def marketplace_publica(request):
	ofertas = OfertaResiduo.objects.filter(disponible=True).order_by('-fecha_publicacion')[:3]
	demandas = DemandaResiduo.objects.filter(activa=True).order_by('-fecha_publicacion')[:6]
	return render(request, 'marketplace.html', {'ofertas': ofertas, 'demandas': demandas})



# OFERTAS DE RESIDUO
@login_required
def lista_ofertas(request):
	empresas = request.user.empresa_profiles.all()
	if empresas.exists():
		mis_ofertas = OfertaResiduo.objects.filter(empresa__in=empresas).order_by('-fecha_publicacion')
		otras_ofertas = OfertaResiduo.objects.exclude(empresa__in=empresas).order_by('-fecha_publicacion')
	else:
		mis_ofertas = OfertaResiduo.objects.none()
		otras_ofertas = OfertaResiduo.objects.all().order_by('-fecha_publicacion')
	return render(request, 'lista_ofertas.html', {'mis_ofertas': mis_ofertas, 'otras_ofertas': otras_ofertas})


@login_required
def crear_oferta(request):
	from accounts.models import EmpresaProfile
	empresas = EmpresaProfile.objects.filter(user=request.user)
	user_empresa = empresas.first() if empresas.exists() else None
	print("Empresas del usuario logueado:", list(empresas))
	if user_empresa:
		print("Establecimientos asociados:", list(user_empresa.establecimientos.all()))
	if request.method == 'POST':
		form = OfertaResiduoForm(request.POST, empresa=user_empresa)
		if form.is_valid():
			oferta = form.save(commit=False)
			oferta.empresa = user_empresa
			oferta.save()
			return redirect('marketplace:lista_ofertas')
	else:
		form = OfertaResiduoForm(empresa=user_empresa)
	return render(request, 'crear_oferta.html', {'form': form})

@login_required
def detalle_oferta(request, pk):
	oferta = get_object_or_404(OfertaResiduo, pk=pk)
	return render(request, 'detalle_oferta.html', {'oferta': oferta})

@login_required
def eliminar_oferta(request, pk):
	oferta = get_object_or_404(OfertaResiduo, pk=pk)
	if request.method == 'POST':
		oferta.delete()
		return redirect('marketplace:lista_ofertas')
	return render(request, 'eliminar_oferta.html', {'oferta': oferta})

# DEMANDAS DE RESIDUO
@login_required
def lista_demandas(request):
	empresas = request.user.empresa_profiles.all()
	if empresas.exists():
		mis_demandas = DemandaResiduo.objects.filter(empresa__in=empresas).order_by('-fecha_publicacion')
		otras_demandas = DemandaResiduo.objects.exclude(empresa__in=empresas).order_by('-fecha_publicacion')
	else:
		mis_demandas = DemandaResiduo.objects.none()
		otras_demandas = DemandaResiduo.objects.all().order_by('-fecha_publicacion')
	return render(request, 'lista_demandas.html', {'mis_demandas': mis_demandas, 'otras_demandas': otras_demandas})

@login_required
def crear_demanda(request):
	empresas = request.user.empresa_profiles.all()
	empresa = empresas.first() if empresas.exists() else None
	if request.method == 'POST':
		form = DemandaResiduoForm(request.POST, empresa=empresa)
		if form.is_valid():
			demanda = form.save(commit=False)
			demanda.empresa = empresa
			demanda.save()
			return redirect('marketplace:lista_demandas')
	else:
		form = DemandaResiduoForm(empresa=empresa)
	return render(request, 'crear_demanda.html', {'form': form})

@login_required
def detalle_demanda(request, pk):
	demanda = get_object_or_404(DemandaResiduo, pk=pk)
	return render(request, 'detalle_demanda.html', {'demanda': demanda})

@login_required
def eliminar_demanda(request, pk):
	demanda = get_object_or_404(DemandaResiduo, pk=pk)
	if request.method == 'POST':
		demanda.delete()
		return redirect('marketplace:lista_demandas')
	return render(request, 'eliminar_demanda.html', {'demanda': demanda})
