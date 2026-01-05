"""
Vistas para el formulario de Caracterización Productiva.
Permite caracterizar qué produce la empresa, cuándo y cómo lo hace.
"""
import json
import os
import unicodedata
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from .models import (
    EmpresaProfile, Establecimiento, CaracterizacionProductiva, EspecieProducida,
    TemporalidadProductiva, ResiduoDerivado
)


def cargar_configuracion(archivo):
    """Cargar archivo JSON de configuración"""
    ruta = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', archivo)
    with open(ruta, 'r', encoding='utf-8') as f:
        return json.load(f)


def normalizar_codigo(texto):
    """Normalizar texto para usarlo como código (minúsculas, sin acentos, guiones bajos)"""
    # Remover acentos
    texto_normalizado = ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )
    # Convertir a minúsculas y reemplazar espacios por guiones bajos
    return texto_normalizado.lower().replace(' ', '_').replace('-', '_')


@login_required
def caracterizacion_productiva(request, establecimiento_pk):
    """Vista principal: muestra caracterizaciones por actividad económica del establecimiento"""
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_pk)
    empresa = establecimiento.empresa
    
    # Verificar que el usuario sea dueño
    if empresa.user != request.user:
        messages.error(request, 'No tienes permiso para acceder a este establecimiento.')
        return redirect('usuarios:perfil_usuario')
    
    # Obtener actividades económicas de la empresa
    actividades = empresa.actividades_economicas or []
    
    if not actividades:
        messages.warning(request, 'Debes agregar actividades económicas a la empresa primero.')
        return redirect('usuarios:editar_empresa', pk=empresa.pk)
    
    # Obtener o crear caracterizaciones para cada actividad del establecimiento
    caracterizaciones = []
    for actividad in actividades:
        codigo_actividad = normalizar_codigo(actividad)
        caract, created = CaracterizacionProductiva.objects.get_or_create(
            establecimiento=establecimiento,
            actividad_economica=actividad,
            defaults={'actividad_economica_codigo': codigo_actividad}
        )
        caracterizaciones.append(caract)
    
    context = {
        'empresa': empresa,
        'establecimiento': establecimiento,
        'caracterizaciones': caracterizaciones,
    }
    return render(request, 'caracterizacion/inicio.html', context)


@login_required
def caracterizacion_especies(request, caracterizacion_pk):
    """Paso 1: Selección de especies producidas"""
    caracterizacion = get_object_or_404(CaracterizacionProductiva, pk=caracterizacion_pk)
    
    # Verificar que el usuario sea dueño
    if caracterizacion.establecimiento.empresa.user != request.user:
        messages.error(request, 'No tienes permiso para acceder a esta caracterización.')
        return redirect('usuarios:perfil_usuario')
    
    # Cargar especies disponibles
    especies_config = cargar_configuracion('especies_por_actividad.json')
    codigo_actividad = caracterizacion.actividad_economica_codigo
    especies_disponibles = especies_config.get(codigo_actividad, especies_config.get('default', {})).get('especies', [])
    
    # Obtener especies ya seleccionadas
    especies_seleccionadas = EspecieProducida.objects.filter(caracterizacion=caracterizacion)
    especies_seleccionadas_codigos = [normalizar_codigo(esp.nombre_especie) for esp in especies_seleccionadas]
    especies_data = {normalizar_codigo(esp.nombre_especie): esp for esp in especies_seleccionadas}
    
    if request.method == 'POST':
        # Procesar formulario
        especies_marcadas = request.POST.getlist('especies_seleccionadas')
        
        if not especies_marcadas:
            messages.error(request, 'Debe seleccionar al menos una especie.')
            return redirect('usuarios:caracterizacion_especies', caracterizacion_pk=caracterizacion.pk)
        
        # Eliminar especies no marcadas
        codigos_marcados = []
        for codigo in especies_marcadas:
            # Buscar el nombre de la especie
            nombre_especie = next((esp['nombre'] for esp in especies_disponibles if esp['codigo'] == codigo), None)
            if nombre_especie:
                codigos_marcados.append(nombre_especie)
        
        EspecieProducida.objects.filter(caracterizacion=caracterizacion).exclude(
            nombre_especie__in=codigos_marcados
        ).delete()
        
        # Crear o actualizar especies marcadas
        for codigo_especie in especies_marcadas:
            cantidad = request.POST.get(f'cantidad_{codigo_especie}')
            unidad = request.POST.get(f'unidad_{codigo_especie}')
            
            # Buscar nombre de especie
            especie_info = next((esp for esp in especies_disponibles if esp['codigo'] == codigo_especie), None)
            if not especie_info:
                continue
                
            nombre_especie = especie_info['nombre']
            
            # Verificar si es "Otro"
            es_otro = codigo_especie == 'otro'
            descripcion_otro = request.POST.get('descripcion_otro', '') if es_otro else ''
            
            # Validar datos
            if cantidad:
                try:
                    cantidad = float(cantidad)
                    if cantidad <= 0:
                        messages.error(request, f'La cantidad para {nombre_especie} debe ser mayor a 0.')
                        continue
                except (ValueError, TypeError):
                    messages.error(request, f'Cantidad inválida para {nombre_especie}.')
                    continue
            else:
                messages.error(request, f'Debe ingresar una cantidad para {nombre_especie}.')
                continue
            
            especie, created = EspecieProducida.objects.update_or_create(
                caracterizacion=caracterizacion,
                nombre_especie=nombre_especie,
                defaults={
                    'es_otro': es_otro,
                    'descripcion_otro': descripcion_otro,
                    'cantidad': cantidad,
                    'unidad': unidad or 'kg/año',
                }
            )
        
        messages.success(request, 'Especies guardadas correctamente.')
        return redirect('usuarios:caracterizacion_temporalidad', caracterizacion_pk=caracterizacion.pk)
    
    context = {
        'caracterizacion': caracterizacion,
        'especies_disponibles': especies_disponibles,
        'especies_seleccionadas': especies_seleccionadas_codigos,
        'especies_data': especies_data,
    }
    return render(request, 'caracterizacion/especies.html', context)


@login_required
def caracterizacion_temporalidad(request, caracterizacion_pk):
    """Paso 2: Matriz de temporalidad (labores × meses)"""
    caracterizacion = get_object_or_404(CaracterizacionProductiva, pk=caracterizacion_pk)
    
    # Verificar que el usuario sea dueño
    if caracterizacion.establecimiento.empresa.user != request.user:
        messages.error(request, 'No tienes permiso para acceder a esta caracterización.')
        return redirect('usuarios:perfil_usuario')
    
    # Cargar labores disponibles
    labores_config = cargar_configuracion('labores_por_actividad.json')
    codigo_actividad = caracterizacion.actividad_economica_codigo
    labores_disponibles = labores_config.get(codigo_actividad, labores_config.get('default', {})).get('labores', [])
    
    # Obtener temporalidades existentes
    temporalidades = TemporalidadProductiva.objects.filter(caracterizacion=caracterizacion)
    temporalidades_dict = {temp.labor_codigo: temp for temp in temporalidades}
    
    if request.method == 'POST':
        # Procesar matriz
        for labor in labores_disponibles:
            codigo_labor = labor['codigo']
            
            # Obtener o crear temporalidad
            temp, created = TemporalidadProductiva.objects.get_or_create(
                caracterizacion=caracterizacion,
                labor_codigo=codigo_labor,
                defaults={'labor': labor['nombre']}
            )
            
            # Actualizar meses
            temp.enero = f'labor_{codigo_labor}_1' in request.POST
            temp.febrero = f'labor_{codigo_labor}_2' in request.POST
            temp.marzo = f'labor_{codigo_labor}_3' in request.POST
            temp.abril = f'labor_{codigo_labor}_4' in request.POST
            temp.mayo = f'labor_{codigo_labor}_5' in request.POST
            temp.junio = f'labor_{codigo_labor}_6' in request.POST
            temp.julio = f'labor_{codigo_labor}_7' in request.POST
            temp.agosto = f'labor_{codigo_labor}_8' in request.POST
            temp.septiembre = f'labor_{codigo_labor}_9' in request.POST
            temp.octubre = f'labor_{codigo_labor}_10' in request.POST
            temp.noviembre = f'labor_{codigo_labor}_11' in request.POST
            temp.diciembre = f'labor_{codigo_labor}_12' in request.POST
            temp.save()
        
        messages.success(request, 'Temporalidad guardada correctamente.')
        return redirect('usuarios:caracterizacion_residuos', caracterizacion_pk=caracterizacion.pk)
    
    # Nombres de meses
    meses = [
        'Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun',
        'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'
    ]
    
    context = {
        'caracterizacion': caracterizacion,
        'labores_disponibles': labores_disponibles,
        'temporalidades_dict': temporalidades_dict,
        'meses': meses,
    }
    return render(request, 'caracterizacion/temporalidad.html', context)


@login_required
def caracterizacion_residuos(request, caracterizacion_pk):
    """Paso 3: Derivación y confirmación de residuos"""
    caracterizacion = get_object_or_404(CaracterizacionProductiva, pk=caracterizacion_pk)
    
    # Verificar que el usuario sea dueño
    if caracterizacion.establecimiento.empresa.user != request.user:
        messages.error(request, 'No tienes permiso para acceder a esta caracterización.')
        return redirect('usuarios:perfil_usuario')
    
    # Obtener labores activas (con al menos un mes marcado)
    temporalidades = TemporalidadProductiva.objects.filter(caracterizacion=caracterizacion)
    labores_activas = [temp.labor_codigo for temp in temporalidades if temp.tiene_meses_activos()]
    
    if not labores_activas:
        messages.warning(request, 'Debes completar la matriz de temporalidad antes de caracterizar residuos.')
        return redirect('usuarios:caracterizacion_temporalidad', caracterizacion_pk=caracterizacion.pk)
    
    # Cargar matriz de residuos
    matriz_residuos = cargar_configuracion('matriz_residuos.json')
    codigo_actividad = caracterizacion.actividad_economica_codigo
    residuos_config = matriz_residuos.get(codigo_actividad, matriz_residuos.get('default', {}))
    
    # Cargar labores para obtener nombres
    labores_config = cargar_configuracion('labores_por_actividad.json')
    labores_info = labores_config.get(codigo_actividad, labores_config.get('default', {})).get('labores', [])
    labores_dict = {labor['codigo']: labor['nombre'] for labor in labores_info}
    
    # Derivar residuos posibles
    residuos_vistos = set()
    
    for labor_codigo in labores_activas:
        residuos_labor = residuos_config.get(labor_codigo, [])
        for residuo in residuos_labor:
            codigo = residuo['codigo']
            if codigo not in residuos_vistos:
                residuos_vistos.add(codigo)
                # Obtener o crear residuo derivado
                residuo_obj, created = ResiduoDerivado.objects.get_or_create(
                    caracterizacion=caracterizacion,
                    residuo_codigo=codigo,
                    defaults={
                        'tipo_residuo': residuo['nombre'],
                        'descripcion': residuo.get('descripcion', ''),
                        'estado': 'propuesto',
                        'labores_asociadas': [labor_codigo]
                    }
                )
                if not created:
                    # Actualizar labores asociadas
                    labores = residuo_obj.labores_asociadas or []
                    if labor_codigo not in labores:
                        labores.append(labor_codigo)
                        residuo_obj.labores_asociadas = labores
                        residuo_obj.save()
    
    # Obtener residuos existentes con información estructurada
    residuos_existentes = ResiduoDerivado.objects.filter(caracterizacion=caracterizacion)
    
    # Preparar datos para template
    residuos_para_template = []
    for residuo in residuos_existentes:
        labores_nombres = [labores_dict.get(codigo, codigo) for codigo in (residuo.labores_asociadas or [])]
        residuos_para_template.append({
            'codigo': residuo.residuo_codigo,
            'nombre': residuo.tipo_residuo,
            'descripcion': residuo.descripcion,
            'tipo_residuo': residuo.tipo_residuo,
            'estado': residuo.estado,
            'labores_asociadas': labores_nombres,
        })
    
    if request.method == 'POST':
        # Procesar confirmaciones
        for residuo in residuos_existentes:
            codigo = residuo.residuo_codigo
            estado_seleccionado = request.POST.get(f'residuo_{codigo}')
            
            if estado_seleccionado:
                residuo.estado = estado_seleccionado
                residuo.save()
        
        messages.success(request, 'Residuos caracterizados correctamente.')
        return redirect('usuarios:caracterizacion_comercializacion', caracterizacion_pk=caracterizacion.pk)
    
    context = {
        'caracterizacion': caracterizacion,
        'residuos_derivados': residuos_para_template,
    }
    return render(request, 'caracterizacion/residuos.html', context)


@login_required
def caracterizacion_comercializacion(request, caracterizacion_pk):
    """Paso 4: Comercialización"""
    caracterizacion = get_object_or_404(CaracterizacionProductiva, pk=caracterizacion_pk)
    
    # Verificar que el usuario sea dueño
    if caracterizacion.establecimiento.empresa.user != request.user:
        messages.error(request, 'No tienes permiso para acceder a esta caracterización.')
        return redirect('usuarios:perfil_usuario')
    
    # Regiones de Chile con códigos
    regiones_chile = [
        ('XV', 'Arica y Parinacota'),
        ('I', 'Tarapacá'),
        ('II', 'Antofagasta'),
        ('III', 'Atacama'),
        ('IV', 'Coquimbo'),
        ('V', 'Valparaíso'),
        ('RM', 'Metropolitana'),
        ('VI', "O'Higgins"),
        ('VII', 'Maule'),
        ('XVI', 'Ñuble'),
        ('VIII', 'Biobío'),
        ('IX', 'La Araucanía'),
        ('XIV', 'Los Ríos'),
        ('X', 'Los Lagos'),
        ('XI', 'Aysén'),
        ('XII', 'Magallanes')
    ]
    
    if request.method == 'POST':
        comercializacion_interna = 'comercializacion_interna' in request.POST
        comercializacion_externa = 'comercializacion_externa' in request.POST
        alcance = request.POST.get('alcance_geografico', '')
        regiones = request.POST.getlist('regiones_comercializacion') if alcance == 'nacional' else []
        
        # Validaciones
        if not comercializacion_interna and not comercializacion_externa:
            messages.error(request, 'Debe seleccionar al menos un tipo de comercialización.')
            return redirect('usuarios:caracterizacion_comercializacion', caracterizacion_pk=caracterizacion.pk)
        
        if not alcance:
            messages.error(request, 'Debe seleccionar un alcance geográfico.')
            return redirect('usuarios:caracterizacion_comercializacion', caracterizacion_pk=caracterizacion.pk)
        
        if alcance == 'nacional' and not regiones:
            messages.error(request, 'Debe seleccionar al menos una región.')
            return redirect('usuarios:caracterizacion_comercializacion', caracterizacion_pk=caracterizacion.pk)
        
        caracterizacion.comercializacion_interna = comercializacion_interna
        caracterizacion.comercializacion_externa = comercializacion_externa
        caracterizacion.alcance_geografico = alcance
        caracterizacion.regiones_comercializacion = regiones
        caracterizacion.completado = True
        caracterizacion.save()
        
        messages.success(request, '¡Caracterización productiva completada exitosamente!')
        return redirect('usuarios:perfil_empresa', pk=caracterizacion.empresa.pk)
    
    context = {
        'caracterizacion': caracterizacion,
        'regiones_choices': regiones_chile,
    }
    return render(request, 'caracterizacion/comercializacion.html', context)
