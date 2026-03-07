# Caracterización Productiva

Este documento describe la evolución del proceso de caracterización productiva desde la **Versión 1** (base original) hasta la **Versión 2** (refactorización con perfiles sectoriales, campaña agrícola y módulo de diagnóstico de residuos), con los modelos completos, flujos de datos y archivos modificados para poder replicar los cambios.

---

## Índice

1. [Contexto y modelos transversales](#contexto-y-modelos-transversales)
2. [Versión 1 — Flujo genérico de 4 pasos](#versión-1--flujo-genérico-de-4-pasos)
3. [Versión 2 — Perfiles sectoriales, Campaña Agrícola y Diagnóstico de Residuos](#versión-2--perfiles-sectoriales-campaña-agrícola-y-diagnóstico-de-residuos)
4. [Diferencias entre versiones por archivo](#diferencias-entre-versiones-por-archivo)
5. [Migraciones necesarias](#migraciones-necesarias)

---

## Contexto y modelos transversales

Los modelos `EmpresaProfile` y `Establecimiento` son la base de ambas versiones. No cambiaron entre V1 y V2.

### EmpresaProfile (`accounts/models.py`)

```python
class EmpresaProfile(models.Model):
    user = ForeignKey(User, on_delete=CASCADE, related_name='empresa_profiles')
    # Datos del representante/contacto usuario
    nombre = CharField(max_length=150)
    apellido = CharField(max_length=150)
    correo = EmailField()
    telefono = CharField(max_length=50, blank=True, null=True)
    # Datos de contacto empresa (si son distintos del usuario)
    empresa_contacto_nombre = CharField(max_length=150, blank=True, null=True)
    empresa_contacto_apellido = CharField(max_length=150, blank=True, null=True)
    empresa_contacto_email = EmailField(blank=True, null=True)
    empresa_contacto_telefono = CharField(max_length=50, blank=True, null=True)
    # Datos de la empresa
    empresa = CharField(max_length=200)          # razón social o nombre comercial
    rol = CharField(choices=ROL_CHOICES)          # extraccion_primaria | productor | packing | ...
    roles_secundarios = JSONField(default=list)   # lista de roles si rol == "mixto"
    rol_otro = CharField(blank=True, null=True)
    macrosector = CharField(choices=MACROSECTOR_CHOICES, default='agricultura...')
    sector_productivo = CharField(choices=SECTOR_PRODUCTIVO_CHOICES, default='agricola')
    sectorial = CharField(max_length=200, blank=True, null=True)
    actividades_economicas = JSONField(default=list)
    actividad_economica_codigos = JSONField(default=list)
    region = CharField(max_length=150)
    provincia = CharField(max_length=150)
    comuna = CharField(max_length=150)
    calle_numero = CharField(max_length=255)
    fecha_registro = DateTimeField(auto_now_add=True)
```

**ROL_CHOICES:** extraccion_primaria · productor · packing · industrial_transformador · acopio_almacenamiento · logistica · distribuidor · comercializador · usuario_consumidor_final · gestor_residuos · servicios · otro · mixto

**MACROSECTOR_CHOICES (21 opciones):** desde Agricultura/Ganadería/Silvicultura/Pesca hasta Organizaciones Extraterritoriales.

---

### Establecimiento (`accounts/models.py`)

```python
class Establecimiento(models.Model):
    empresa = ForeignKey(EmpresaProfile, on_delete=CASCADE, related_name='establecimientos')
    nombre_establecimiento = CharField(max_length=200)
    tipo_establecimiento = CharField(choices=TIPO_ESTABLECIMIENTO_CHOICES, blank=True)
    direccion = CharField(max_length=255)
    region = CharField(max_length=100, blank=True)
    provincia = CharField(max_length=100, blank=True)
    comuna = CharField(max_length=100, blank=True)
    # Datos sectoriales propios del establecimiento (pueden diferir de la empresa)
    macrosector = CharField(max_length=100, blank=True, null=True)
    sectorial = CharField(max_length=200, blank=True, null=True)
    actividades_economicas = JSONField(default=list)
    actividad_economica_codigos = JSONField(default=list)
    fecha_creacion = DateTimeField(auto_now_add=True)
```

**TIPO_ESTABLECIMIENTO_CHOICES:** casa_matriz · planta_produccion · planta_procesamiento · bodega · centro_distribucion · oficina_comercial · punto_venta · otro

**Relación clave:** `establecimiento.sectorial` es el campo que en V2 se cruza contra `SECTORIAL_PERFIL_MAP` para determinar qué perfil sectorial crear.

---

## Versión 1 — Flujo genérico de 4 pasos

### Descripción

La primera versión implementó un flujo de 4 pasos para caracterizar productivamente cualquier establecimiento **agrícola** (detectado por lista fija de códigos). Se crea un objeto `CaracterizacionProductiva` por cada actividad económica del establecimiento.

### Detección del sector (V1)

```python
# accounts/views_caracterizacion.py.bak
SECTORIALES_AGRICOLAS = ["A01", "A02", "A03", "A05"]
if establecimiento.sectorial in SECTORIALES_AGRICOLAS:
    if PerfilAgricola.objects.filter(establecimiento=establecimiento).exists():
        return redirect('perfil_agricola_detail', ...)
    else:
        return redirect('perfil_agricola_create', ...)
# Si no es agrícola → mensaje "en construcción" y redirect a perfil_empresa
```

### Flujo de 4 pasos (V1)

```
Establecimiento (sectorial agrícola)
    │
    ▼  POST /iniciar_caracterizacion/
    CaracterizacionProductiva (uno por actividad económica)
    │
    ▼  Paso 1
    EspecieProducida (N especies seleccionadas + cantidad/unidad)
    │
    ▼  Paso 2
    TemporalidadProductiva (labor × mes: 12 booleans por labor)
    │
    ▼  Paso 3
    ResiduoDerivado (derivado desde matriz_residuos.json, confirmar/descartar)
    │
    ▼  Paso 4
    CaracterizacionProductiva.comercializacion_interna/externa + alcance_geografico
```

### Modelo CaracterizacionProductiva (V1 → V2, campo renombrado)

```python
class CaracterizacionProductiva(models.Model):
    establecimiento = ForeignKey(Establecimiento, on_delete=CASCADE,
                                 related_name='caracterizaciones_productivas',
                                 null=True, blank=True)
    actividad_economica = CharField(max_length=200)
    actividad_economica_codigo = CharField(max_length=50, blank=True)
    fecha_creacion = DateTimeField(auto_now_add=True)
    fecha_actualizacion = DateTimeField(auto_now=True)
    completado = BooleanField(default=False)

    # Comercialización (campos renombrados en V2)
    # V1: tipo_comercializacion / alcance_comercializacion
    # V2: campos separados por tipo y alcance
    comercializacion_interna = BooleanField(default=False)
    comercializacion_externa = BooleanField(default=False)
    alcance_geografico = CharField(choices=[
        ('local','Local/Regional'),
        ('nacional','Nacional'),
        ('internacional','Internacional'),
    ], blank=True)
    regiones_comercializacion = JSONField(default=list)

    class Meta:
        unique_together = ['establecimiento', 'actividad_economica']
```

### Modelo EspecieProducida

```python
class EspecieProducida(models.Model):
    caracterizacion = ForeignKey(CaracterizacionProductiva, on_delete=CASCADE,
                                  related_name='especies_producidas')
    nombre_especie = CharField(max_length=200)
    es_otro = BooleanField(default=False)
    descripcion_otro = CharField(max_length=200, blank=True)
    cantidad = DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    unidad = CharField(choices=[
        ('kg_año','kg/año'), ('ton_año','toneladas/año'),
        ('kg_temporada','kg/temporada'), ('ton_temporada','toneladas/temporada'),
        ('unidades_año','unidades/año'), ('litros_año','litros/año'),
    ], default='kg_año')
```

### Modelo TemporalidadProductiva

```python
class TemporalidadProductiva(models.Model):
    caracterizacion = ForeignKey(CaracterizacionProductiva, on_delete=CASCADE,
                                  related_name='temporalidades')
    labor = CharField(max_length=200)
    labor_codigo = CharField(max_length=50, blank=True)
    # 12 campos booleanos: uno por mes
    enero = BooleanField(default=False)
    febrero = BooleanField(default=False)
    marzo = BooleanField(default=False)
    abril = BooleanField(default=False)
    mayo = BooleanField(default=False)
    junio = BooleanField(default=False)
    julio = BooleanField(default=False)
    agosto = BooleanField(default=False)
    septiembre = BooleanField(default=False)
    octubre = BooleanField(default=False)
    noviembre = BooleanField(default=False)
    diciembre = BooleanField(default=False)

    # Métodos de utilidad
    def tiene_meses_activos(self): ...  # retorna True si algún mes está en True
    def meses_activos(self): ...        # retorna lista de int [1..12] de meses activos

    class Meta:
        unique_together = ['caracterizacion', 'labor_codigo']
```

### Modelo ResiduoDerivado

```python
class ResiduoDerivado(models.Model):
    caracterizacion = ForeignKey(CaracterizacionProductiva, on_delete=CASCADE,
                                  related_name='residuos_derivados')
    tipo_residuo = CharField(max_length=200)
    residuo_codigo = CharField(max_length=50, blank=True)
    descripcion = TextField(blank=True)
    estado = CharField(choices=[
        ('propuesto','Propuesto por el sistema'),
        ('confirmado','Confirmado por la empresa'),
        ('descartado','Descartado por la empresa'),
    ], default='propuesto')
    # Labores que originan este residuo (cruzado con matriz_residuos.json)
    labores_asociadas = JSONField(default=list)

    class Meta:
        unique_together = ['caracterizacion', 'residuo_codigo']
```

### Templates del flujo de 4 pasos

`accounts/templates/caracterizacion/`

| Archivo | Paso | URL name |
|---------|------|----------|
| `inicio.html` | — | `caracterizacion_productiva` |
| `especies.html` | 1/4 | `caracterizacion_especies` |
| `temporalidad.html` | 2/4 | `caracterizacion_temporalidad` |
| `residuos.html` | 3/4 | `caracterizacion_residuos` |
| `comercializacion.html` | 4/4 | `caracterizacion_comercializacion` |

### Archivos de datos JSON (sin cambios entre V1 y V2)

`accounts/static/data/`

| Archivo | Descripción |
|---------|-------------|
| `especies_cereales_oleaginosas_forrajeras.json` | Listado de especies por categoría (CEREALES / OLEAGINOSAS / FORRAJERAS: Gramíneas, Leguminosas, Crucíferas) |
| `labores_por_actividad.json` | Labores disponibles indexadas por código de actividad económica |
| `matriz_residuos.json` | Residuos posibles por labor (`{actividad: {labor_codigo: [{codigo, nombre, descripcion}]}}`) |

---

## Versión 2 — Perfiles sectoriales, Campaña Agrícola y Diagnóstico de Residuos

### Descripción

V2 introduce tres subsistemas nuevos:

1. **SECTORIAL_PERFIL_MAP + Perfiles sectoriales**: mapeo dinámico de sectorial → clase de perfil, reemplazando la lista fija de códigos.
2. **Campaña Agrícola (7 pasos)**: flujo estructurado por año de campaña, orientado a agricultura, con ficha por especie, temporalidad por especie y residuos con código LER.
3. **Diagnóstico Productivo de Residuos**: módulo autónomo con espacios operativos → residuos generados → gestión actual, con estados de avance.

---

### Módulo 1 — Sistema de Perfiles Sectoriales

#### Mapa SECTORIAL_PERFIL_MAP

```python
# accounts/models.py
SECTORIAL_PERFIL_MAP = {
    # Agrícola → PerfilAgricola
    "cultivo_plantas_no_perennes":               "PerfilAgricola",
    "cultivo_plantas_perennes":                  "PerfilAgricola",
    "propagacion_plantas":                       "PerfilAgricola",
    "cultivo_productos_agricolas_con_ganaderia": "PerfilAgricola",
    # Ganadero → PerfilGanadero
    "ganaderia":                                 "PerfilGanadero",
    # Servicios agrícolas → PerfilServiciosAgricolas
    "apoyo_agricultura_ganaderia_poscosecha":    "PerfilServiciosAgricolas",
    # Forestal → PerfilForestal
    "silvicultura_otras_actividades_forestales": "PerfilForestal",
    "extraccion_madera":                         "PerfilForestal",
    "recoleccion_productos_forestales_no_madera":"PerfilForestal",
    "servicios_apoyo_silvicultura":              "PerfilForestal",
    # Pesca/Acuicultura
    "pesca":                                     "PerfilPesca",
    "acuicultura":                               "PerfilAcuicultura",
}
```

#### Lógica de despacho en la vista (V2)

```python
# accounts/views_caracterizacion.py
def caracterizacion_productiva(request, establecimiento_pk):
    sectorial_code = establecimiento.sectorial or ''
    perfil_class_name = SECTORIAL_PERFIL_MAP.get(sectorial_code)

    if perfil_class_name:
        if perfil_class_name == 'PerfilAgricola':
            if PerfilAgricola.objects.filter(establecimiento=establecimiento).exists():
                return redirect('usuarios:perfil_agricola_detail', ...)
            else:
                return redirect('usuarios:perfil_agricola_create', ...)
        else:
            # Otros perfiles usan vista genérica
            return redirect('usuarios:perfil_sectorial', ..., perfil=perfil_class_name)

    # Sin sectorial asignado → redirect a detalle_establecimiento (V2)
    # V1 redirigía a perfil_empresa
    return redirect('usuarios:detalle_establecimiento', ...)
```

#### PerfilAgricola (6 bloques)

```python
class PerfilAgricola(models.Model):
    establecimiento = OneToOneField('Establecimiento', related_name='perfil_agricola')

    # BLOQUE 1 — Unidad productiva
    nombre_unidad_productiva = CharField(max_length=200)
    tipo_unidad_productiva = CharField(choices=[
        "Predio", "Parcela", "Invernadero",
        "Centro de propagación", "Otro"
    ])

    # BLOQUE 2 — Superficies y sistema
    superficie_total = DecimalField(8,2)             # ha
    superficie_bajo_riego = DecimalField(8,2)        # ha
    superficie_productiva = DecimalField(8,2)        # ha
    sistema_productivo = CharField(choices=[
        "Convencional", "Orgánico certificado",
        "Agroecológico", "Mixto"
    ])
    certificaciones = JSONField(default=list)
    certificacion_otro = CharField(blank=True)

    # BLOQUE 3 — Personal
    trabajadores_permanentes = PositiveIntegerField()
    trabajadores_temporales = PositiveIntegerField()
    externaliza_labores = BooleanField(default=False)
    tiene_asesor_tecnico = BooleanField(default=False)

    # BLOQUE 4 — Infraestructura
    bodega_insumos = BooleanField(default=False)
    bodega_productos = BooleanField(default=False)
    packing = BooleanField(default=False)
    camara_frio = BooleanField(default=False)
    invernaderos = BooleanField(default=False)
    sistema_compostaje = BooleanField(default=False)
    area_almacenamiento_residuos = BooleanField(default=False)
    area_residuos_peligrosos = BooleanField(default=False)
    pozo_lavado_maquinaria = BooleanField(default=False)
    zona_acopio_organico = BooleanField(default=False)

    # BLOQUE 5 — Gestión de residuos
    separa_residuos_origen = BooleanField(default=False)
    separa_residuos_peligrosos = BooleanField(default=False)
    compostaje_interno = BooleanField(default=False)
    reincorpora_organicos = BooleanField(default=False)
    tiene_gestor_autorizado = BooleanField(default=False)
    nombre_gestor = CharField(max_length=100, blank=True)
    frecuencia_retiro = CharField(choices=[
        "Semanal", "Quincenal", "Mensual", "Eventual"
    ], blank=True)

    # BLOQUE 6 — Transporte y logística
    transporte_propio = BooleanField(default=False)
    transporte_externo = BooleanField(default=False)
    distancia_centro_acopio = DecimalField(8,2, null=True, blank=True)  # km
    distancia_mercado = DecimalField(8,2, null=True, blank=True)        # km
```

#### Otros perfiles sectoriales

```python
class PerfilGanadero(models.Model):
    establecimiento = OneToOneField('Establecimiento', related_name='perfil_ganadero')
    tipo_ganado = CharField(max_length=100)
    cantidad_animales = PositiveIntegerField()
    sistema_produccion = CharField(max_length=100, blank=True)
    infraestructura = TextField(blank=True)

class PerfilServiciosAgricolas(models.Model):
    establecimiento = OneToOneField('Establecimiento', related_name='perfil_servicios_agricolas')
    tipo_servicio = CharField(max_length=100)
    maquinaria = TextField(blank=True)
    personal = PositiveIntegerField()

class PerfilForestal(models.Model):
    establecimiento = OneToOneField('Establecimiento', related_name='perfil_forestal')
    superficie_forestal_ha = DecimalField(8, 2)
    especies_forestales = TextField(blank=True)
    manejo_forestal = CharField(max_length=100, blank=True)

class PerfilPesca(models.Model):
    establecimiento = OneToOneField('Establecimiento', related_name='perfil_pesca')
    tipo_pesca = CharField(max_length=100)
    embarcaciones = PositiveIntegerField()
    volumen_desembarque = DecimalField(10, 2)  # ton/año

class PerfilAcuicultura(models.Model):
    establecimiento = OneToOneField('Establecimiento', related_name='perfil_acuicultura')
    especie_cultivada = CharField(max_length=100)
    volumen_produccion = DecimalField(10, 2)   # ton/año
    sistema_cultivo = CharField(max_length=100, blank=True)
```

**Perfil sectorial genérico (para sectoriales sin perfil dedicado):**

```python
class PerfilSectorial(models.Model):
    establecimiento = OneToOneField('Establecimiento', related_name='perfil_sectorial')
    sectorial = CharField(choices=[
        "agricultura","ganaderia","caza",
        "silvicultura","pesca","acuicultura"
    ])
    data = JSONField(default=dict, blank=True)   # estructura flexible según sectorial
    creado_en = DateTimeField(auto_now_add=True)
    actualizado_en = DateTimeField(auto_now=True)
```

---

### Módulo 2 — Campaña Agrícola (7 pasos)

Flujo alternativo al de 4 pasos, orientado a registrar la información productiva **por año de campaña**. Cada campaña tiene sus propias especies, temporalidades, labores y residuos.

#### Modelos de Campaña

```python
class CampaniaAgricola(models.Model):
    establecimiento = ForeignKey('Establecimiento', on_delete=CASCADE, related_name='campanias')
    anio = PositiveIntegerField()              # año de la campaña, ej: 2025
    nombre = CharField(max_length=100, blank=True)
    actividad_codigo = CharField(max_length=50)   # código de la actividad productiva (JSON)
    observaciones = TextField(blank=True)
    fecha_creacion = DateTimeField(auto_now_add=True)
    fecha_modificacion = DateTimeField(auto_now=True)

class CampaniaEspecie(models.Model):
    campania = ForeignKey(CampaniaAgricola, on_delete=CASCADE, related_name='especies')
    especie_codigo = CharField(max_length=50)   # código del JSON de especies
    especie_nombre = CharField(max_length=100)
    superficie_ha = DecimalField(8, 2)
    produccion = DecimalField(12, 2, null=True, blank=True)
    unidad_produccion = CharField(max_length=10, blank=True)  # kg, ton, etc.
    destino = CharField(max_length=30, blank=True)            # autoconsumo, venta, etc.
    observacion = TextField(blank=True)

class CampaniaEspecieTemporalidad(models.Model):
    especie = ForeignKey(CampaniaEspecie, on_delete=CASCADE, related_name='temporalidades')
    mes_inicio_siembra = PositiveSmallIntegerField()   # 1-12
    mes_inicio_cosecha = PositiveSmallIntegerField()   # 1-12
    mes_fin_cosecha = PositiveSmallIntegerField()      # 1-12
    meses_intensidad = JSONField(default=list)         # lista de int, ej: [3,4,5]
    cosecha_escalonada = BooleanField(default=False)

class CampaniaLabor(models.Model):
    campania = ForeignKey(CampaniaAgricola, on_delete=CASCADE, related_name='labores')
    labor_codigo = CharField(max_length=50)
    labor_nombre = CharField(max_length=100)
    meses_ejecucion = JSONField(default=list)    # lista de int [1..12]
    intensidad = CharField(max_length=10, blank=True)
    observacion = CharField(max_length=200, blank=True)

class CampaniaResiduo(models.Model):
    campania = ForeignKey(CampaniaAgricola, on_delete=CASCADE, related_name='residuos')
    labor_codigo = CharField(max_length=50)
    residuo_codigo = CharField(max_length=50)
    residuo_nombre = CharField(max_length=100)
    generado = BooleanField(default=False)
    cantidad = DecimalField(12, 2, null=True, blank=True)
    unidad = CharField(max_length=10, blank=True)    # kg, ton, L, m3
    periodicidad = CharField(max_length=20, blank=True)        # anual, mensual, por_evento
    metodo_estimacion = CharField(max_length=30, blank=True)   # pesaje, factura, estimacion
    ler_codigo = CharField(max_length=20, blank=True)
    ler_descripcion = CharField(max_length=200, blank=True)
```

#### Diagrama de relaciones (Campaña Agrícola)

```
Establecimiento
    └── CampaniaAgricola (anio, actividad_codigo)
            ├── CampaniaEspecie (especie_codigo, superficie_ha, produccion)
            │       └── CampaniaEspecieTemporalidad (siembra, cosecha, meses_intensidad)
            ├── CampaniaLabor (labor_codigo, meses_ejecucion)
            └── CampaniaResiduo (residuo_codigo, generado, cantidad, LER)
```

#### Flujo de 7 pasos (Campaña Agrícola)

| Paso | Template | Descripción |
|------|----------|-------------|
| 1 | `paso1_cabecera.html` | Año de campaña, nombre opcional, actividad productiva |
| 2 | `paso2_actividad_especies.html` | Selección de actividad (dropdown) y especies (checkboxes) |
| 3 | `paso3_ficha_especie.html` | Formset: superficie, producción, unidad, destino por especie |
| 4 | `paso4_temporalidad.html` | Formset: mes siembra, mes inicio/fin cosecha, intensidad por especie |
| 5 | `paso5_labores.html` | Checkboxes de labores realizadas en la campaña |
| 6 | `paso6_residuos.html` | Tabla: generado (bool), cantidad, unidad, periodicidad, LER por residuo×labor |
| 7 | `paso7_resumen.html` | Vista de solo lectura: todas las tablas de la campaña completada |

Templates en: `accounts/templates/accounts/campania_agricola/`

---

### Módulo 3 — Diagnóstico Productivo de Residuos

Módulo autónomo vinculado a `EmpresaProfile` (y opcionalmente a un `Establecimiento`). Permite registrar espacios operativos, los residuos que genera cada espacio y la gestión actual.

#### DiagnosticoProductivo

```python
class DiagnosticoProductivo(models.Model):
    empresa = ForeignKey(EmpresaProfile, on_delete=CASCADE,
                          related_name='diagnosticos_productivos')
    establecimiento = ForeignKey('Establecimiento', on_delete=CASCADE,
                                  related_name='diagnosticos_productivos',
                                  blank=True, null=True)
    estado = CharField(choices=[
        ('iniciado',              'Iniciado'),
        ('roles_validados',       'Roles Validados'),
        ('espacios_identificados','Espacios Identificados'),
        ('residuos_caracterizados','Residuos Caracterizados'),
        ('cuantificacion_completa','Cuantificación Completa'),
        ('gestion_registrada',    'Gestión Registrada'),
        ('completo',              'Completo'),
    ], default='iniciado')
    fecha_creacion = DateTimeField(auto_now_add=True)
    fecha_actualizacion = DateTimeField(auto_now=True)
    roles_validados = JSONField(default=list)   # roles corregidos/validados por el usuario
    observaciones = TextField(blank=True)
```

**Estados del diagnóstico (flujo lineal):**
`iniciado → roles_validados → espacios_identificados → residuos_caracterizados → cuantificacion_completa → gestion_registrada → completo`

#### EspacioOperativo

```python
class EspacioOperativo(models.Model):
    diagnostico = ForeignKey(DiagnosticoProductivo, on_delete=CASCADE,
                              related_name='espacios_operativos')
    tipo = CharField(choices=[
        'campo','planta_produccion','planta_procesamiento','bodega',
        'centro_distribucion','punto_venta','oficina','taller',
        'laboratorio','cocina','sala_ventas','packing','frigorifico','otro'
    ])
    nombre_custom = CharField(max_length=200, blank=True)   # nombre específico del espacio
    descripcion = TextField(blank=True)
    superficie_m2 = DecimalField(10, 2, blank=True, null=True)
```

#### ResiduoGenerado

```python
class ResiduoGenerado(models.Model):
    diagnostico = ForeignKey(DiagnosticoProductivo, on_delete=CASCADE,
                              related_name='residuos_generados')
    espacio = ForeignKey(EspacioOperativo, on_delete=SET_NULL,
                          related_name='residuos', blank=True, null=True)
    tipo = CharField(choices=[
        # Orgánicos: organico_vegetal, organico_animal, organico_mixto
        # Envases: carton, papel, plastico_pet, plastico_hdpe, plastico_pvc,
        #          plastico_ldpe, plastico_pp, plastico_ps, plastico_otros,
        #          vidrio, metal_acero, metal_aluminio, metal_otros, madera, textil
        # Peligrosos: quimico_agrochemical, quimico_limpieza, aceite_usado,
        #             bateria, luminaria, residuo_sanitario
        # Electrónicos: raee
        # Otros: inertes, neumaticos, otro
    ])
    descripcion_custom = CharField(max_length=200, blank=True)
    # Cuantificación
    cantidad_estimada = DecimalField(10, 2, blank=True, null=True)
    unidad_medida = CharField(choices=['kg','ton','m3','litros','unidades'], default='kg')
    orden_magnitud = CharField(choices=[
        '< 10','10-50','50-100','100-500','500-1000','> 1000'
    ], blank=True)
    periodicidad = CharField(max_length=50, blank=True)     # mensual, semanal, anual
    # Características
    es_peligroso = BooleanField(default=False)
    es_reciclable = BooleanField(default=False)
    derivado_de_actividad = CharField(max_length=200, blank=True)
```

#### GestionResiduo

```python
class GestionResiduo(models.Model):
    residuo = ForeignKey(ResiduoGenerado, on_delete=CASCADE, related_name='gestiones')
    tipo_gestion = CharField(choices=[
        'reuso_interno','reciclaje_externo','compostaje',
        'valorizacion_energetica','disposicion_final',
        'tratamiento_especial','acopio_temporal','ninguna','otro'
    ])
    descripcion = TextField(blank=True)
    # Gestor externo (opcional)
    gestor_nombre = CharField(max_length=200, blank=True)
    gestor_autorizado = BooleanField(default=False)
    frecuencia = CharField(max_length=100, blank=True)      # diaria, semanal, mensual
    costo_mensual = DecimalField(10, 2, blank=True, null=True)
```

#### Diagrama de relaciones (Diagnóstico de Residuos)

```
EmpresaProfile ──── DiagnosticoProductivo (estado: iniciado → completo)
Establecimiento ──┘       │
                          ├── EspacioOperativo (tipo, superficie_m2)
                          │       └── ResiduoGenerado (tipo, cantidad, es_peligroso)
                          │               └── GestionResiduo (tipo_gestion, gestor, costo)
                          └── roles_validados (JSONField)
```

---

## Diferencias entre versiones por archivo

### `accounts/models.py`

| Elemento | V1 | V2 |
|----------|----|----|
| Detección de sectorial | Lista fija en `views.py` | `SECTORIAL_PERFIL_MAP` dict en `models.py` |
| Perfiles sectoriales | Solo `PerfilAgricola` (básico, sin bloques) | `PerfilAgricola` (6 bloques completos) + `PerfilGanadero`, `PerfilServiciosAgricolas`, `PerfilForestal`, `PerfilPesca`, `PerfilAcuicultura`, `PerfilSectorial` genérico |
| Campaña agrícola | No existe | `CampaniaAgricola`, `CampaniaEspecie`, `CampaniaEspecieTemporalidad`, `CampaniaLabor`, `CampaniaResiduo` |
| Diagnóstico de residuos | No existe | `DiagnosticoProductivo`, `EspacioOperativo`, `ResiduoGenerado`, `GestionResiduo` |
| `CaracterizacionProductiva` comercialización | `tipo_comercializacion`, `alcance_comercializacion` | `comercializacion_interna`, `comercializacion_externa`, `alcance_geografico` |
| `ProduccionAnualEstablecimiento` | No existe | Modelo auxiliar agregado |

### `accounts/views_caracterizacion.py`

| Aspecto | V1 (`.bak`) | V2 (actual) |
|---------|------------|-------------|
| Detección de sector | `if sectorial in ["A01","A02","A03","A05"]` | `SECTORIAL_PERFIL_MAP.get(sectorial_code)` |
| Verificación propiedad | Inline en cada vista | `verificar_propietario(request, establecimiento)` |
| Verificación propiedad caracterización | Inline en cada vista | `verificar_propietario_caracterizacion(request, caracterizacion)` |
| Carga de especies | `open(json_path)` dentro de `caracterizacion_especies` | `cargar_especies_organizadas()` función auxiliar |
| Asignación de meses (temporalidad) | 12 líneas explícitas `temp.enero = ...` | `for mes_field in MESES_FIELDS: setattr(temp, mes_field, ...)` |
| Import de modelos | `from accounts.models import PerfilAgricola` dentro de la función | Al inicio del módulo |
| Fallback sin sectorial | Redirect a `perfil_empresa` | Redirect a `detalle_establecimiento` |
| Subcategorías forrajeras | Strings con tildes `'GRAMÍNEAS'`, `'CRUCÍFERAS'` | Sin tildes `'GRAMINEAS'`, `'CRUCIFERAS'` |

### `accounts/forms_caracterizacion.py`

| Formulario | V1 (`.bak`) | V2 (actual) |
|------------|------------|-------------|
| `CaracterizacionProductivaForm` fields | `tipo_comercializacion`, `alcance_comercializacion`, `regiones_comercializacion` | `comercializacion_interna`, `comercializacion_externa`, `alcance_geografico`, `regiones_comercializacion` |
| Widgets V1 | `RadioSelect` para tipo y alcance | `CheckboxInput` para interna/externa, `RadioSelect` para alcance_geografico |

### Nuevos templates (V2)

`accounts/templates/accounts/campania_agricola/`:

| Archivo | Paso | Descripción |
|---------|------|-------------|
| `paso1_cabecera.html` | 1 | Año, nombre de campaña, actividad |
| `paso2_actividad_especies.html` | 2 | Actividad productiva + selección de especies |
| `paso3_ficha_especie.html` | 3 | Formset: superficie, producción, destino por especie |
| `paso4_temporalidad.html` | 4 | Formset: meses siembra/cosecha por especie |
| `paso5_labores.html` | 5 | Selección de labores de la campaña |
| `paso6_residuos.html` | 6 | Residuos × labor con cantidad, LER, método estimación |
| `paso7_resumen.html` | 7 | Resumen completo de la campaña |

---

## Migraciones necesarias

Al pasar de V1 a V2, ejecutar:

```bash
python manage.py makemigrations accounts
python manage.py migrate
```

**Nuevas tablas creadas:**

| Modelo | Tabla Django |
|--------|-------------|
| `CampaniaAgricola` | `accounts_campaniaagricola` |
| `CampaniaEspecie` | `accounts_campaniaespecie` |
| `CampaniaEspecieTemporalidad` | `accounts_campaniaespecietemporalidad` |
| `CampaniaLabor` | `accounts_campanialabor` |
| `CampaniaResiduo` | `accounts_campaniaresiduo` |
| `PerfilAgricola` | `accounts_perilagricola` |
| `PerfilGanadero` | `accounts_perfilganadero` |
| `PerfilServiciosAgricolas` | `accounts_perfilserviciosagricolas` |
| `PerfilForestal` | `accounts_perfilforestal` |
| `PerfilPesca` | `accounts_perfilpesca` |
| `PerfilAcuicultura` | `accounts_perfilacuicultura` |
| `PerfilSectorial` | `accounts_perfilsectorial` |
| `DiagnosticoProductivo` | `accounts_diagnosticoproductivo` |
| `EspacioOperativo` | `accounts_espaciooperativo` |
| `ResiduoGenerado` | `accounts_residuogenerado` |
| `GestionResiduo` | `accounts_gestionresiduo` |
| `ProduccionAnualEstablecimiento` | `accounts_produccionanualestablecimiento` |

**Campos alterados en tabla existente (`CaracterizacionProductiva`):**

| Campo eliminado (V1) | Campo nuevo (V2) |
|---------------------|-----------------|
| `tipo_comercializacion` (CharField) | `comercializacion_interna` (BooleanField) |
| `alcance_comercializacion` (CharField) | `comercializacion_externa` (BooleanField) |
| — | `alcance_geografico` (CharField con choices) |

> **Nota:** si la base de datos ya tiene datos en V1, generar la migración de alteración manualmente para evitar pérdida de datos:
> ```python
> # En la migración generada, reemplazar RemoveField + AddField por AlterField si se quiere preservar datos
> ```

---

## Resumen de archivos modificados

| Archivo | Tipo de cambio |
|---------|---------------|
| `accounts/models.py` | Nuevos modelos: `SECTORIAL_PERFIL_MAP`, 6 perfiles sectoriales, 5 modelos de campaña, 4 modelos de diagnóstico de residuos, `ProduccionAnualEstablecimiento` |
| `accounts/views_caracterizacion.py` | Refactorización: funciones auxiliares, detección por mapa, `setattr` para meses, imports al inicio, fallback corregido |
| `accounts/forms_caracterizacion.py` | Cambio de campos: `tipo_comercializacion`/`alcance_comercializacion` → `comercializacion_interna`/`comercializacion_externa`/`alcance_geografico` |
| `accounts/templates/accounts/campania_agricola/paso*.html` | 7 templates nuevos del flujo de campaña agrícola |
| `accounts/migrations/` | Nuevas migraciones para todos los modelos agregados |

> Los archivos `.bak` conservan el código original de V1 y sirven de referencia para comparar o revertir:
> - `accounts/views_caracterizacion.py.bak`
> - `accounts/forms_caracterizacion.py.bak`