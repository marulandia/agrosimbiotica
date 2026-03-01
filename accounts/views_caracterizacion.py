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
    """Vista principal: muestra estado de caracterizaciones o página de inicio"""
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_pk)
    empresa = establecimiento.empresa
    
    # Verificar que el usuario sea dueño
    if empresa.user != request.user:
        messages.error(request, 'No tienes permiso para acceder a este establecimiento.')
        return redirect('usuarios:perfil_usuario')
    
    # Obtener actividades económicas de la empresa
    actividades = empresa.actividades_economicas or []

    # Validar macrosector: sólo 'A' tiene caracterización productiva
    if establecimiento.macrosector and establecimiento.macrosector != 'agricultura_ganaderia_silvicultura_pesca':
        messages.info(request, 'CARACTERIZACIÓN PRODUCTIVA EN CONSTRUCCIÓN para este macrosector.')
        return redirect('usuarios:perfil_empresa', pk=empresa.pk)

    if not actividades:
        messages.warning(request, 'Debes agregar actividades económicas a la empresa primero.')
        return redirect('usuarios:editar_empresa', pk=empresa.pk)

    # Obtener caracterizaciones existentes para este establecimiento
    caracterizaciones = CaracterizacionProductiva.objects.filter(
        establecimiento=establecimiento
    )

    context = {
        'empresa': empresa,
        'establecimiento': establecimiento,
        'caracterizaciones': caracterizaciones,
        'tiene_caracterizaciones': caracterizaciones.exists(),
    }
    return render(request, 'caracterizacion/inicio.html', context)


@login_required
def iniciar_caracterizacion(request, establecimiento_pk):
    """Crea las caracterizaciones y redirige al primer paso"""
    if request.method != 'POST':
        return redirect('usuarios:caracterizacion_productiva', establecimiento_pk=establecimiento_pk)
    
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_pk)
    empresa = establecimiento.empresa
    
    # Verificar que el usuario sea dueño
    if empresa.user != request.user:
        messages.error(request, 'No tienes permiso para acceder a este establecimiento.')
        return redirect('usuarios:perfil_usuario')
    
    # Obtener actividades económicas de la empresa
    actividades = empresa.actividades_economicas or []
    
    # Verificar que no existan caracterizaciones ya
    caracterizaciones_existentes = CaracterizacionProductiva.objects.filter(
        establecimiento=establecimiento
    )
    
    if caracterizaciones_existentes.exists():
        messages.warning(request, 'Ya existen caracterizaciones para este establecimiento.')
        return redirect('usuarios:caracterizacion_productiva', establecimiento_pk=establecimiento.pk)
    
    # Crear caracterizaciones para cada actividad económica
    caracterizaciones_creadas = []
    for actividad in actividades:
        codigo_actividad = normalizar_codigo(actividad)
        caract = CaracterizacionProductiva.objects.create(
            establecimiento=establecimiento,
            actividad_economica=actividad,
            actividad_economica_codigo=codigo_actividad
        )
        caracterizaciones_creadas.append(caract)
    
    # Redirigir al primer paso de la primera caracterización
    if caracterizaciones_creadas:
        primera_caracterizacion = caracterizaciones_creadas[0]
        messages.success(request, 'Caracterización iniciada. Complete los 4 pasos.')
        return redirect('usuarios:caracterizacion_especies', caracterizacion_pk=primera_caracterizacion.pk)
    
    messages.error(request, 'No se pudieron crear las caracterizaciones.')
    return redirect('usuarios:caracterizacion_productiva', establecimiento_pk=establecimiento.pk)


@login_required
def caracterizacion_especies(request, caracterizacion_pk):
    """Paso 1: Selección de especies producidas"""
    import json
    import os
    from django.conf import settings
    
    caracterizacion = get_object_or_404(CaracterizacionProductiva, pk=caracterizacion_pk)
    
    # Verificar que el usuario sea dueño
    if caracterizacion.establecimiento.empresa.user != request.user:
        messages.error(request, 'No tienes permiso para acceder a esta caracterización.')
        return redirect('usuarios:perfil_usuario')
    
    # Cargar especies desde el JSON específico
    json_path = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', 'especies_cereales_oleaginosas_forrajeras.json')
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            especies_config = json.load(f)
        
        # Organizar especies por categoría principal
        categorias_organizadas = {
            'CEREALES': [],
            'OLEAGINOSAS': [],
            'FORRAJERAS': {
                'GRAMÍNEAS': [],
                'LEGUMINOSAS': [],
                'CRUCÍFERAS': []
            }
        }
        
        for categoria in especies_config['categorias']:
            nombre_cat = categoria['nombre']
            especies = [{
                'codigo': str(esp['id']),
                'nombre': esp['nombre'],
                'nombre_cientifico': esp.get('nombre_cientifico', '')
            } for esp in categoria['especies']]
            
            if 'CEREALES' in nombre_cat:
                categorias_organizadas['CEREALES'].extend(especies)
            elif 'OLEAGINOSAS' in nombre_cat:
                categorias_organizadas['OLEAGINOSAS'].extend(especies)
            elif 'GRAMÍNEAS' in nombre_cat:
                categorias_organizadas['FORRAJERAS']['GRAMÍNEAS'].extend(especies)
            elif 'LEGUMINOSAS' in nombre_cat:
                categorias_organizadas['FORRAJERAS']['LEGUMINOSAS'].extend(especies)
            elif 'CRUCÍFERAS' in nombre_cat or 'OTROS' in nombre_cat:
                categorias_organizadas['FORRAJERAS']['CRUCÍFERAS'].extend(especies)
        
        # Mantener compatibilidad con código existente
        especies_disponibles = []
        for cat_principal, contenido in categorias_organizadas.items():
            if cat_principal == 'FORRAJERAS':
                for subcat, especies in contenido.items():
                    especies_disponibles.extend(especies)
            else:
                especies_disponibles.extend(contenido)
                
    except FileNotFoundError:
        messages.error(request, 'No se encontró el archivo de especies.')
        categorias_organizadas = {'CEREALES': [], 'OLEAGINOSAS': [], 'FORRAJERAS': {'GRAMÍNEAS': [], 'LEGUMINOSAS': [], 'CRUCÍFERAS': []}}
        especies_disponibles = []
    
    # Obtener especies ya seleccionadas
    especies_seleccionadas = EspecieProducida.objects.filter(caracterizacion=caracterizacion)
    especies_seleccionadas_codigos = [str(esp.codigo_especie) if hasattr(esp, 'codigo_especie') else normalizar_codigo(esp.nombre_especie) for esp in especies_seleccionadas]
    
    # Crear diccionario con datos completos de especies guardadas (usando código como key)
    especies_guardadas = {}
    for esp in especies_seleccionadas:
        # Buscar el código correspondiente en especies_disponibles
        codigo = None
        for esp_disp in especies_disponibles:
            if esp_disp['nombre'] == esp.nombre_especie:
                codigo = esp_disp['codigo']
                break
        if codigo:
            especies_guardadas[codigo] = {
                'cantidad': float(esp.cantidad) if esp.cantidad else 0,  # Convertir Decimal a float
                'unidad': esp.unidad,
                'nombre': esp.nombre_especie
            }
    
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
    
    # Serializar especies_guardadas a JSON para el template
    import json as json_lib
    especies_guardadas_json = json_lib.dumps(especies_guardadas)
    
    context = {
        'caracterizacion': caracterizacion,
        'especies_disponibles': especies_disponibles,
        'categorias_organizadas': categorias_organizadas,
        'especies_seleccionadas': especies_seleccionadas_codigos,
        'especies_guardadas': especies_guardadas_json,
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
    
    # Primero, obtener todos los residuos existentes
    residuos_existentes = ResiduoDerivado.objects.filter(caracterizacion=caracterizacion)
    
    # Actualizar o limpiar labores_asociadas de residuos existentes
    for residuo_obj in residuos_existentes:
        # Filtrar solo las labores que siguen activas
        labores_actualizadas = [
            labor for labor in (residuo_obj.labores_asociadas or [])
            if labor in labores_activas
        ]
        residuo_obj.labores_asociadas = labores_actualizadas
        residuo_obj.save()
        
        # Si no quedan labores asociadas, eliminar el residuo
        if not labores_actualizadas:
            residuo_obj.delete()
    
    # Derivar residuos posibles desde las labores activas
    residuos_por_codigo = {}  # {codigo_residuo: config_residuo}
    
    for labor_codigo in labores_activas:
        residuos_labor = residuos_config.get(labor_codigo, [])
        for residuo in residuos_labor:
            codigo = residuo['codigo']
            if codigo not in residuos_por_codigo:
                residuos_por_codigo[codigo] = residuo
            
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
                # Actualizar labores asociadas solo si no está ya en la lista
                labores = residuo_obj.labores_asociadas or []
                if labor_codigo not in labores:
                    labores.append(labor_codigo)
                    residuo_obj.labores_asociadas = labores
                    residuo_obj.save()
    
    # Obtener residuos actualizados después de la limpieza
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


@login_required
def eliminar_caracterizacion(request, caracterizacion_pk):
    """Eliminar una caracterización productiva y todos sus datos relacionados"""
    caracterizacion = get_object_or_404(CaracterizacionProductiva, pk=caracterizacion_pk)
    
    # Verificar que el usuario sea dueño
    if caracterizacion.establecimiento.empresa.user != request.user:
        messages.error(request, 'No tienes permiso para eliminar esta caracterización.')
        return redirect('usuarios:perfil_usuario')
    
    if request.method == 'POST':
        establecimiento_pk = caracterizacion.establecimiento.pk
        actividad = caracterizacion.actividad_economica
        
        # Limpiar sesión si hay wizard state guardado
        if 'caracterizacion_id' in request.session:
            if request.session['caracterizacion_id'] == caracterizacion_pk:
                del request.session['caracterizacion_id']
        
        if 'wizard_step' in request.session:
            del request.session['wizard_step']
        
        # Eliminar explícitamente los relacionados (aunque CASCADE debería hacerlo)
        # Esto asegura que todo se borre correctamente
        caracterizacion.especies_producidas.all().delete()
        caracterizacion.temporalidades.all().delete()
        caracterizacion.residuos_derivados.all().delete()
        # Comercialización (si existe el modelo)
        if hasattr(caracterizacion, 'comercializaciones'):
            caracterizacion.comercializaciones.all().delete()
        
        # Finalmente eliminar la caracterización
        caracterizacion.delete()
        
        messages.success(request, f'Caracterización de "{actividad}" eliminada exitosamente.')
        # Redirigir SIN ?crear=true para evitar recreación
        return redirect('usuarios:detalle_establecimiento', establecimiento_id=establecimiento_pk)
    
    # Si no es POST, redirigir al detalle del establecimiento
    return redirect('usuarios:detalle_establecimiento', establecimiento_id=caracterizacion.establecimiento.pk)
