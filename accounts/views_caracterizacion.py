"""
Vistas para el formulario de Caracterizacion Productiva.
Permite caracterizar que produce la empresa, cuando y como lo hace.
"""
import json
import os
import unicodedata

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import (
    CaracterizacionProductiva,
    EspecieProducida,
    Establecimiento,
    PerfilAgricola,
    ResiduoDerivado,
    SECTORIAL_PERFIL_MAP,
    TemporalidadProductiva,
)


# =============================================
# UTILIDADES
# =============================================

def cargar_configuracion(archivo):
    """Cargar archivo JSON de configuracion desde accounts/static/data/"""
    ruta = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', archivo)
    with open(ruta, 'r', encoding='utf-8') as f:
        return json.load(f)


def normalizar_codigo(texto):
    """Normalizar texto para usarlo como codigo (minusculas, sin acentos, guiones bajos)"""
    texto_normalizado = ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )
    return texto_normalizado.lower().replace(' ', '_').replace('-', '_')


def verificar_propietario(request, establecimiento):
    """Verifica que el usuario autenticado sea dueno del establecimiento."""
    return establecimiento.empresa.user == request.user


def verificar_propietario_caracterizacion(request, caracterizacion):
    """Verifica que el usuario autenticado sea dueno de la caracterizacion."""
    return caracterizacion.establecimiento.empresa.user == request.user


def cargar_especies_organizadas():
    """
    Carga y organiza las especies desde el JSON.
    Retorna (categorias_organizadas, especies_disponibles).
    """
    especies_config = cargar_configuracion('especies_cereales_oleaginosas_forrajeras.json')

    categorias_organizadas = {
        'CEREALES': [],
        'OLEAGINOSAS': [],
        'FORRAJERAS': {
            'GRAMINEAS': [],
            'LEGUMINOSAS': [],
            'CRUCIFERAS': []
        }
    }

    for categoria in especies_config.get('categorias', []):
        nombre_cat = categoria['nombre']
        especies = [{
            'codigo': str(esp['id']),
            'nombre': esp['nombre'],
            'nombre_cientifico': esp.get('nombre_cientifico', '')
        } for esp in categoria.get('especies', [])]

        if 'CEREALES' in nombre_cat:
            categorias_organizadas['CEREALES'].extend(especies)
        elif 'OLEAGINOSAS' in nombre_cat:
            categorias_organizadas['OLEAGINOSAS'].extend(especies)
        elif 'GRAMINEAS' in nombre_cat or 'GRAM' in nombre_cat:
            categorias_organizadas['FORRAJERAS']['GRAMINEAS'].extend(especies)
        elif 'LEGUMINOSAS' in nombre_cat:
            categorias_organizadas['FORRAJERAS']['LEGUMINOSAS'].extend(especies)
        elif 'CRUCIFERAS' in nombre_cat or 'OTROS' in nombre_cat or 'CRUC' in nombre_cat:
            categorias_organizadas['FORRAJERAS']['CRUCIFERAS'].extend(especies)

    # Lista plana de todas las especies
    especies_disponibles = []
    for cat_principal, contenido in categorias_organizadas.items():
        if cat_principal == 'FORRAJERAS':
            for subcat_especies in contenido.values():
                especies_disponibles.extend(subcat_especies)
        else:
            especies_disponibles.extend(contenido)

    return categorias_organizadas, especies_disponibles


# =============================================
# VISTAS PRINCIPALES
# =============================================

@login_required
def caracterizacion_productiva(request, establecimiento_pk):
    """Vista principal: redirige al perfil sectorial correspondiente segun el sectorial del establecimiento."""
    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_pk)

    if not verificar_propietario(request, establecimiento):
        messages.error(request, 'No tienes permiso para acceder a este establecimiento.')
        return redirect('usuarios:perfil_usuario')

    # Determinar el perfil sectorial segun sectorial del establecimiento
    sectorial_code = establecimiento.sectorial or ''
    perfil_class_name = SECTORIAL_PERFIL_MAP.get(sectorial_code)

    if perfil_class_name:
        # Redirigir al perfil sectorial correspondiente (crear o ver detalle)
        if perfil_class_name == 'PerfilAgricola':
            # PerfilAgricola tiene vistas dedicadas
            if PerfilAgricola.objects.filter(establecimiento=establecimiento).exists():
                return redirect('usuarios:perfil_agricola_detail', establecimiento_id=establecimiento.pk)
            else:
                return redirect('usuarios:perfil_agricola_create', establecimiento_id=establecimiento.pk)
        else:
            # Otros perfiles sectoriales usan el sistema generico
            return redirect('usuarios:perfil_sectorial', establecimiento_id=establecimiento.pk, perfil=perfil_class_name)

    # Si no hay sectorial definido, mostrar mensaje y volver
    messages.warning(request, 'Este establecimiento no tiene un sectorial asignado. Edite el establecimiento para definir su actividad economica.')
    return redirect('usuarios:detalle_establecimiento', establecimiento_id=establecimiento.pk)


@login_required
def iniciar_caracterizacion(request, establecimiento_pk):
    """Crea las caracterizaciones y redirige al primer paso."""
    if request.method != 'POST':
        return redirect('usuarios:caracterizacion_productiva', establecimiento_pk=establecimiento_pk)

    establecimiento = get_object_or_404(Establecimiento, pk=establecimiento_pk)

    if not verificar_propietario(request, establecimiento):
        messages.error(request, 'No tienes permiso para acceder a este establecimiento.')
        return redirect('usuarios:perfil_usuario')

    empresa = establecimiento.empresa

    # Obtener actividades economicas del establecimiento o empresa
    actividades = establecimiento.actividades_economicas or empresa.actividades_economicas or []

    # Verificar que no existan caracterizaciones ya
    if CaracterizacionProductiva.objects.filter(establecimiento=establecimiento).exists():
        messages.warning(request, 'Ya existen caracterizaciones para este establecimiento.')
        return redirect('usuarios:caracterizacion_productiva', establecimiento_pk=establecimiento.pk)

    # Crear caracterizaciones para cada actividad economica
    caracterizaciones_creadas = []
    for actividad in actividades:
        codigo_actividad = normalizar_codigo(actividad)
        caract = CaracterizacionProductiva.objects.create(
            establecimiento=establecimiento,
            actividad_economica=actividad,
            actividad_economica_codigo=codigo_actividad
        )
        caracterizaciones_creadas.append(caract)

    if caracterizaciones_creadas:
        messages.success(request, 'Caracterizacion iniciada. Complete los 4 pasos.')
        return redirect('usuarios:caracterizacion_especies', caracterizacion_pk=caracterizaciones_creadas[0].pk)

    messages.error(request, 'No se pudieron crear las caracterizaciones. Verifique que el establecimiento tenga actividades economicas definidas.')
    return redirect('usuarios:caracterizacion_productiva', establecimiento_pk=establecimiento.pk)


# =============================================
# PASO 1: ESPECIES PRODUCIDAS
# =============================================

@login_required
def caracterizacion_especies(request, caracterizacion_pk):
    """Paso 1: Seleccion de especies producidas."""
    caracterizacion = get_object_or_404(CaracterizacionProductiva, pk=caracterizacion_pk)

    if not verificar_propietario_caracterizacion(request, caracterizacion):
        messages.error(request, 'No tienes permiso para acceder a esta caracterizacion.')
        return redirect('usuarios:perfil_usuario')

    # Cargar especies organizadas por categoria
    try:
        categorias_organizadas, especies_disponibles = cargar_especies_organizadas()
    except FileNotFoundError:
        messages.error(request, 'No se encontro el archivo de especies.')
        categorias_organizadas = {
            'CEREALES': [], 'OLEAGINOSAS': [],
            'FORRAJERAS': {'GRAMINEAS': [], 'LEGUMINOSAS': [], 'CRUCIFERAS': []}
        }
        especies_disponibles = []

    # Obtener especies ya seleccionadas
    especies_seleccionadas = EspecieProducida.objects.filter(caracterizacion=caracterizacion)

    # Crear diccionario de especies guardadas keyed por codigo
    especies_guardadas = {}
    especies_seleccionadas_codigos = []
    for esp in especies_seleccionadas:
        for esp_disp in especies_disponibles:
            if esp_disp['nombre'] == esp.nombre_especie:
                codigo = esp_disp['codigo']
                especies_seleccionadas_codigos.append(codigo)
                especies_guardadas[codigo] = {
                    'cantidad': float(esp.cantidad) if esp.cantidad else 0,
                    'unidad': esp.unidad,
                    'nombre': esp.nombre_especie
                }
                break

    if request.method == 'POST':
        especies_marcadas = request.POST.getlist('especies_seleccionadas')

        if not especies_marcadas:
            messages.error(request, 'Debe seleccionar al menos una especie.')
            return redirect('usuarios:caracterizacion_especies', caracterizacion_pk=caracterizacion.pk)

        # Mapear codigos a nombres
        codigos_a_nombres = {esp['codigo']: esp['nombre'] for esp in especies_disponibles}
        nombres_marcados = [codigos_a_nombres[c] for c in especies_marcadas if c in codigos_a_nombres]

        # Eliminar especies no marcadas
        EspecieProducida.objects.filter(
            caracterizacion=caracterizacion
        ).exclude(nombre_especie__in=nombres_marcados).delete()

        # Crear o actualizar especies marcadas
        errores = False
        for codigo_especie in especies_marcadas:
            especie_info = next((esp for esp in especies_disponibles if esp['codigo'] == codigo_especie), None)
            if not especie_info:
                continue

            nombre_especie = especie_info['nombre']
            cantidad = request.POST.get(f'cantidad_{codigo_especie}')
            unidad = request.POST.get(f'unidad_{codigo_especie}')
            es_otro = codigo_especie == 'otro'
            descripcion_otro = request.POST.get('descripcion_otro', '') if es_otro else ''

            if cantidad:
                try:
                    cantidad_val = float(cantidad)
                    if cantidad_val <= 0:
                        messages.error(request, f'La cantidad para {nombre_especie} debe ser mayor a 0.')
                        errores = True
                        continue
                except (ValueError, TypeError):
                    messages.error(request, f'Cantidad invalida para {nombre_especie}.')
                    errores = True
                    continue
            else:
                messages.error(request, f'Debe ingresar una cantidad para {nombre_especie}.')
                errores = True
                continue

            EspecieProducida.objects.update_or_create(
                caracterizacion=caracterizacion,
                nombre_especie=nombre_especie,
                defaults={
                    'es_otro': es_otro,
                    'descripcion_otro': descripcion_otro,
                    'cantidad': cantidad_val,
                    'unidad': unidad or 'kg_anio',
                }
            )

        if not errores:
            messages.success(request, 'Especies guardadas correctamente.')
            return redirect('usuarios:caracterizacion_temporalidad', caracterizacion_pk=caracterizacion.pk)

    context = {
        'caracterizacion': caracterizacion,
        'especies_disponibles': especies_disponibles,
        'categorias_organizadas': categorias_organizadas,
        'especies_seleccionadas': especies_seleccionadas_codigos,
        'especies_guardadas': json.dumps(especies_guardadas),
    }
    return render(request, 'caracterizacion/especies.html', context)


# =============================================
# PASO 2: TEMPORALIDAD PRODUCTIVA
# =============================================

MESES_FIELDS = [
    'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
    'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'
]


@login_required
def caracterizacion_temporalidad(request, caracterizacion_pk):
    """Paso 2: Matriz de temporalidad (labores x meses)."""
    caracterizacion = get_object_or_404(CaracterizacionProductiva, pk=caracterizacion_pk)

    if not verificar_propietario_caracterizacion(request, caracterizacion):
        messages.error(request, 'No tienes permiso para acceder a esta caracterizacion.')
        return redirect('usuarios:perfil_usuario')

    # Cargar labores disponibles
    labores_config = cargar_configuracion('labores_por_actividad.json')
    codigo_actividad = caracterizacion.actividad_economica_codigo
    actividad_config = labores_config.get(codigo_actividad, labores_config.get('default', {}))
    labores_disponibles = actividad_config.get('labores', [])

    # Obtener temporalidades existentes
    temporalidades = TemporalidadProductiva.objects.filter(caracterizacion=caracterizacion)
    temporalidades_dict = {temp.labor_codigo: temp for temp in temporalidades}

    if request.method == 'POST':
        for labor in labores_disponibles:
            codigo_labor = labor['codigo']

            temp, created = TemporalidadProductiva.objects.get_or_create(
                caracterizacion=caracterizacion,
                labor_codigo=codigo_labor,
                defaults={'labor': labor['nombre']}
            )

            # Actualizar meses dinamicamente
            for i, mes_field in enumerate(MESES_FIELDS, start=1):
                setattr(temp, mes_field, f'labor_{codigo_labor}_{i}' in request.POST)
            temp.save()

        messages.success(request, 'Temporalidad guardada correctamente.')
        return redirect('usuarios:caracterizacion_residuos', caracterizacion_pk=caracterizacion.pk)

    context = {
        'caracterizacion': caracterizacion,
        'labores_disponibles': labores_disponibles,
        'temporalidades_dict': temporalidades_dict,
        'meses': ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'],
    }
    return render(request, 'caracterizacion/temporalidad.html', context)


# =============================================
# PASO 3: RESIDUOS DERIVADOS
# =============================================

@login_required
def caracterizacion_residuos(request, caracterizacion_pk):
    """Paso 3: Derivacion y confirmacion de residuos."""
    caracterizacion = get_object_or_404(CaracterizacionProductiva, pk=caracterizacion_pk)

    if not verificar_propietario_caracterizacion(request, caracterizacion):
        messages.error(request, 'No tienes permiso para acceder a esta caracterizacion.')
        return redirect('usuarios:perfil_usuario')

    # Obtener labores activas (con al menos un mes marcado)
    temporalidades = TemporalidadProductiva.objects.filter(caracterizacion=caracterizacion)
    labores_activas = [temp.labor_codigo for temp in temporalidades if temp.tiene_meses_activos()]

    if not labores_activas:
        messages.warning(request, 'Debes completar la matriz de temporalidad antes de caracterizar residuos.')
        return redirect('usuarios:caracterizacion_temporalidad', caracterizacion_pk=caracterizacion.pk)

    # Cargar configuracion de residuos y labores
    codigo_actividad = caracterizacion.actividad_economica_codigo
    matriz_residuos = cargar_configuracion('matriz_residuos.json')
    residuos_config = matriz_residuos.get(codigo_actividad, matriz_residuos.get('default', {}))

    labores_config = cargar_configuracion('labores_por_actividad.json')
    labores_info = labores_config.get(codigo_actividad, labores_config.get('default', {})).get('labores', [])
    labores_dict = {labor['codigo']: labor['nombre'] for labor in labores_info}

    # Limpiar residuos cuyas labores ya no esten activas
    for residuo_obj in ResiduoDerivado.objects.filter(caracterizacion=caracterizacion):
        labores_actualizadas = [
            labor for labor in (residuo_obj.labores_asociadas or [])
            if labor in labores_activas
        ]
        if not labores_actualizadas:
            residuo_obj.delete()
        elif labores_actualizadas != (residuo_obj.labores_asociadas or []):
            residuo_obj.labores_asociadas = labores_actualizadas
            residuo_obj.save()

    # Derivar residuos desde labores activas
    for labor_codigo in labores_activas:
        for residuo in residuos_config.get(labor_codigo, []):
            codigo = residuo['codigo']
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
                labores = residuo_obj.labores_asociadas or []
                if labor_codigo not in labores:
                    labores.append(labor_codigo)
                    residuo_obj.labores_asociadas = labores
                    residuo_obj.save()

    # Preparar datos para template
    residuos_existentes = ResiduoDerivado.objects.filter(caracterizacion=caracterizacion)
    residuos_para_template = []
    for residuo in residuos_existentes:
        labores_nombres = [labores_dict.get(c, c) for c in (residuo.labores_asociadas or [])]
        residuos_para_template.append({
            'codigo': residuo.residuo_codigo,
            'nombre': residuo.tipo_residuo,
            'descripcion': residuo.descripcion,
            'tipo_residuo': residuo.tipo_residuo,
            'estado': residuo.estado,
            'labores_asociadas': labores_nombres,
        })

    if request.method == 'POST':
        for residuo in residuos_existentes:
            estado_seleccionado = request.POST.get(f'residuo_{residuo.residuo_codigo}')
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


# =============================================
# PASO 4: COMERCIALIZACION
# =============================================

REGIONES_CHILE = [
    ('XV', 'Arica y Parinacota'),
    ('I', 'Tarapaca'),
    ('II', 'Antofagasta'),
    ('III', 'Atacama'),
    ('IV', 'Coquimbo'),
    ('V', 'Valparaiso'),
    ('RM', 'Metropolitana'),
    ('VI', "O'Higgins"),
    ('VII', 'Maule'),
    ('XVI', 'Nuble'),
    ('VIII', 'Biobio'),
    ('IX', 'La Araucania'),
    ('XIV', 'Los Rios'),
    ('X', 'Los Lagos'),
    ('XI', 'Aysen'),
    ('XII', 'Magallanes'),
]


@login_required
def caracterizacion_comercializacion(request, caracterizacion_pk):
    """Paso 4: Comercializacion."""
    caracterizacion = get_object_or_404(CaracterizacionProductiva, pk=caracterizacion_pk)

    if not verificar_propietario_caracterizacion(request, caracterizacion):
        messages.error(request, 'No tienes permiso para acceder a esta caracterizacion.')
        return redirect('usuarios:perfil_usuario')

    if request.method == 'POST':
        comercializacion_interna = 'comercializacion_interna' in request.POST
        comercializacion_externa = 'comercializacion_externa' in request.POST
        alcance = request.POST.get('alcance_geografico', '')
        regiones = request.POST.getlist('regiones_comercializacion') if alcance == 'nacional' else []

        # Validaciones
        if not comercializacion_interna and not comercializacion_externa:
            messages.error(request, 'Debe seleccionar al menos un tipo de comercializacion.')
            return redirect('usuarios:caracterizacion_comercializacion', caracterizacion_pk=caracterizacion.pk)

        if not alcance:
            messages.error(request, 'Debe seleccionar un alcance geografico.')
            return redirect('usuarios:caracterizacion_comercializacion', caracterizacion_pk=caracterizacion.pk)

        if alcance == 'nacional' and not regiones:
            messages.error(request, 'Debe seleccionar al menos una region.')
            return redirect('usuarios:caracterizacion_comercializacion', caracterizacion_pk=caracterizacion.pk)

        caracterizacion.comercializacion_interna = comercializacion_interna
        caracterizacion.comercializacion_externa = comercializacion_externa
        caracterizacion.alcance_geografico = alcance
        caracterizacion.regiones_comercializacion = regiones
        caracterizacion.completado = True
        caracterizacion.save()

        messages.success(request, 'Caracterizacion productiva completada exitosamente!')
        return redirect('usuarios:perfil_empresa', pk=caracterizacion.establecimiento.empresa.pk)

    context = {
        'caracterizacion': caracterizacion,
        'regiones_choices': REGIONES_CHILE,
    }
    return render(request, 'caracterizacion/comercializacion.html', context)


# =============================================
# ELIMINAR CARACTERIZACION
# =============================================

@login_required
def eliminar_caracterizacion(request, caracterizacion_pk):
    """Eliminar una caracterizacion productiva y todos sus datos relacionados."""
    caracterizacion = get_object_or_404(CaracterizacionProductiva, pk=caracterizacion_pk)

    if not verificar_propietario_caracterizacion(request, caracterizacion):
        messages.error(request, 'No tienes permiso para eliminar esta caracterizacion.')
        return redirect('usuarios:perfil_usuario')

    if request.method == 'POST':
        establecimiento_pk = caracterizacion.establecimiento.pk
        actividad = caracterizacion.actividad_economica

        # CASCADE eliminara los relacionados automaticamente
        caracterizacion.delete()

        messages.success(request, f'Caracterizacion de "{actividad}" eliminada exitosamente.')
        return redirect('usuarios:detalle_establecimiento', establecimiento_id=establecimiento_pk)

    return redirect('usuarios:detalle_establecimiento', establecimiento_id=caracterizacion.establecimiento.pk)
