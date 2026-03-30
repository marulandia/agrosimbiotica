# Caracterización Productiva: flujo, archivos y preguntas de ambos botones

## Contexto de esta pantalla

La tarjeta mostrada en el perfil del establecimiento expone dos acciones:

1. `Completar Perfil Sectorial`
2. `Inscribir campaña anual`

En el caso de la captura, el establecimiento está en:

- Macrosector: `AGRICULTURA, GANADERIA, SILVICULTURA Y PESCA`
- Sectorial: `CULTIVO DE PLANTAS PERENNES`
- Actividades económicas visibles:
  - `Cultivo de cítricos`
  - `Cultivo de frutos oleaginosos (incluye el cultivo de aceitunas)`

En la implementación actual, ese sectorial se resuelve contra el schema base `agricultura`.

---

## Punto de entrada visual

La tarjeta donde aparecen ambos botones está en:

- `accounts/templates/establecimientos/perfil_establecimiento.html`

La vista que entrega ese template es:

- `accounts/views.py` en `detalle_establecimiento`

Los botones apuntan a estas rutas:

- `usuarios:perfil_sectorial`
- `usuarios:campana_sectorial`

Definidas en:

- `accounts/urls.py`

---

## Flujo general previo a ambos botones

Antes de usar cualquiera de los dos botones, el establecimiento debe tener guardados estos datos productivos:

- `macrosector`
- `sectorial`
- `actividades_economicas`
- `actividad_economica_codigos`

Eso se define en crear/editar establecimiento.

### Archivos involucrados

Modelo:

- `accounts/models.py`
  - `class Establecimiento`

Formulario:

- `accounts/forms.py`
  - `class EstablecimientoForm`

Templates del formulario del establecimiento:

- `accounts/templates/establecimientos/crear_establecimiento.html`
- `accounts/templates/establecimientos/editar_establecimiento.html`

JavaScript que construye la cascada macrosector -> sectorial -> actividades:

- `accounts/static/js/estructura_desplegables_accounts.js`

JSON fuente de estructura económica:

- `accounts/static/data/estructura_economica.json`

### Qué hace el JS

`accounts/static/js/estructura_desplegables_accounts.js`:

- carga `estructura_economica.json`
- llena el select de macrosector
- llena el select de sectorial según macrosector
- llena checkboxes de actividades económicas según sectorial
- guarda nombres y códigos de actividades en hidden inputs JSON

Ese es el prerrequisito de ambos botones.

---

## Botón 1: Completar Perfil Sectorial

## Flujo funcional

1. El usuario hace click en `Completar Perfil Sectorial`.
2. Se entra a la ruta `establecimiento/<id>/perfil-sectorial/`.
3. La vista toma `establecimiento.sectorial`.
4. Ese valor se mapea a un schema dinámico.
5. Si hay schema, se renderiza el formulario.
6. Si no hay schema, se muestra la vista `perfil_sectorial_no_schema.html`.
7. En POST, la vista agrupa respuestas por secciones y guarda un `PerfilSectorial`.
8. El guardado se hace en `PerfilSectorial.data` como JSON.

## Archivos del botón 1

Ruta:

- `accounts/urls.py`

Vista:

- `accounts/views.py`
  - `perfil_sectorial_view`

Template principal:

- `accounts/templates/accounts/perfil_sectorial.html`

Template fallback si no hay schema:

- `accounts/templates/accounts/perfil_sectorial_no_schema.html`

Modelo persistente:

- `accounts/models.py`
  - `class PerfilSectorial`

Schemas y mapeo sectorial -> schema:

- `accounts/sectorial_schemas.py`
  - `SECTORIAL_SCHEMAS`
  - `SECTORIAL_TO_SCHEMA`
  - `get_schema_por_sectorial`

## Persistencia del botón 1

Sí persiste en base de datos.

Se guarda en el modelo:

- `PerfilSectorial`

Campos relevantes:

- `establecimiento`
- `sectorial`
- `data`

---

## Preguntas y opciones del botón 1

Para `cultivo_plantas_perennes`, la implementación actual usa el schema `agricultura`.

### Sección A. Identificación productiva

1. `Tipo de agricultura`
   - tradicional
   - tecnificada
   - organica
   - agroecologica
   - mixta

2. `Orientación productiva`
   - fresco
   - industria
   - semillas_plantines
   - forraje
   - mixta

3. `Principal rubro`
   - fruticultura
   - horticultura
   - cereales
   - leguminosas
   - forrajeras
   - mixto
   - otro

4. `Cultivos principales (texto)`
   - respuesta libre

### Sección B. Superficie y unidades productivas

1. `Superficie total (ha)`
   - numérico

2. `Superficie agrícola (ha)`
   - numérico

3. `Superficie invernadero (m2)`
   - numérico
   - opcional

4. `Nº unidades productivas`
   - numérico
   - opcional

### Sección C. Sistema productivo

1. `Sistema de producción`
   - campo_abierto
   - invernadero
   - tunnel
   - mixto

2. `Manejo de suelo`
   - labranza_convencional
   - labranza_minima
   - siembra_directa
   - mulch_plastico
   - cobertura_vegetal
   - otro

3. `¿Usa mecanización?`
   - Sí
   - No

4. `Nivel de tecnificación`
   - bajo
   - medio
   - alto

### Sección D. Agua y riego

1. `¿Tiene riego?`
   - Sí
   - No

2. `Tipo de riego`
   - goteo
   - aspersion
   - gravedad
   - microaspersion
   - otro
   - condicional a `¿Tiene riego? = Sí`

3. `Fuente de agua`
   - canal
   - pozo
   - apr
   - red
   - otra

4. `Infraestructura de riego`
   - tranque
   - estanque
   - bomba
   - filtro
   - cabezal_riego
   - otro

### Sección E. Infraestructura productiva

1. `Infraestructura productiva`
   - bodega_insumos
   - bodega_producto
   - zona_lavado
   - area_seleccion_embalaje
   - packhouse
   - camara_frio
   - freezer
   - compostera
   - otro

2. `¿Tiene área de acopio de residuos?`
   - Sí
   - No

3. `Tipo de área de acopio de residuos`
   - techada
   - intemperie
   - contenedor
   - otro
   - condicional a `¿Tiene área de acopio de residuos? = Sí`

### Sección F. Insumos estructurales

1. `¿Usa fertilizantes?`
   - Sí
   - No

2. `¿Usa fitosanitarios?`
   - Sí
   - No

3. `¿Usa plásticos agrícolas?`
   - Sí
   - No

4. `¿Usa envases y embalajes?`
   - Sí
   - No

5. `¿Usa maquinaria?`
   - Sí
   - No

6. `Observaciones sobre insumos`
   - respuesta libre
   - opcional

### Sección G. Mano de obra

1. `Nº trabajadores permanentes`
   - numérico

2. `Nº trabajadores en temporada alta`
   - numérico

3. `Servicios tercerizados`
   - cosecha
   - fumigacion
   - mantencion_riego
   - transporte
   - packing
   - otro

### Sección H. Comercialización

1. `Destino del producto`
   - feria_local
   - intermediario
   - agroindustria
   - retail
   - exportacion
   - autoconsumo
   - otro

2. `Modalidad de venta`
   - contrato
   - spot
   - mixto

3. `Principal punto de salida`
   - predio
   - centro_acopio
   - mercado
   - planta
   - otro
   - opcional

### Sección I. Gestión de residuos

1. `¿Separa residuos?`
   - Sí
   - No

2. `Tipos de residuos reconocidos`
   - organicos_poda_rastrojo
   - descartes_cosecha
   - plasticos_agricolas
   - envases_embalajes
   - envases_contaminados
   - aceites_lubricantes
   - metales_chatarra
   - otros

3. `Destino actual general`
   - retiro_municipal
   - gestor_autorizado
   - vertedero
   - relleno_sanitario
   - quema
   - entierro
   - reutilizacion_en_predio
   - compostaje
   - desconocido
   - otro

4. `Brechas en la gestión de residuos`
   - falta_infraestructura
   - falta_retiro
   - alto_costo_transporte
   - falta_gestor
   - falta_conocimiento
   - falta_espacio_acopio
   - otro

### Sección J. Interés en valorización

1. `¿Interesado en valorizar?`
   - Sí
   - No

2. `Tipos de valorización de interés`
   - compostaje
   - biogas
   - alimentacion_animal
   - biochar
   - mulch_cobertura
   - reciclaje_plasticos
   - otro

3. `¿Disponible para piloto?`
   - Sí
   - No

---

## Botón 2: Inscribir campaña anual

## Flujo funcional

1. El usuario hace click en `Inscribir campaña anual`.
2. Se entra a la ruta `establecimiento/<id>/campana-sectorial/`.
3. La vista toma `establecimiento.sectorial`.
4. Aplica alias para llevarlo a un schema base.
5. Para este caso, `cultivo_plantas_perennes` se normaliza a `agricultura`.
6. Carga el schema desde `CAMPANA_SCHEMAS`.
7. Además carga JSON auxiliares para cultivos, labores y residuos.
8. Renderiza un formulario dinámico de campaña.
9. En POST procesa los datos y arma una estructura en memoria.
10. Actualmente no persiste campaña en base de datos desde esta vista.
11. Redirige al detalle del establecimiento.

## Archivos del botón 2

Ruta:

- `accounts/urls.py`

Vista:

- `accounts/views.py`
  - `campana_sectorial_view`

Template principal:

- `accounts/templates/accounts/campana_sectorial.html`

Template fallback si no hay schema:

- `accounts/templates/accounts/campana_sectorial_no_schema.html`

Schemas de campaña:

- `accounts/sectorial_schemas.py`
  - `CAMPANA_SCHEMAS`

JSON auxiliares usados por la vista/template:

- `accounts/static/data/especies_cultivos_agricolas.json`
- `accounts/static/data/labores_por_actividad.json`
- `accounts/static/data/matriz_residuos.json`

Modelos existentes relacionados con campañas, pero hoy no conectados a esta vista:

- `accounts/models.py`
  - `CampaniaAgricola`
  - `CampaniaEspecie`
  - `CampaniaEspecieTemporalidad`
  - `CampaniaLabor`
  - `CampaniaResiduo`

## Persistencia del botón 2

En su estado actual, esta vista no guarda la campaña en base de datos.

La lógica actual:

- arma `data`
- procesa temporalidad y residuos
- luego redirige

No hace `create`, `update_or_create` ni `save()` sobre un modelo de campaña dentro de `campana_sectorial_view`.

---

## Preguntas y opciones del botón 2

Para este caso, la campaña usada es `Campaña Agrícola Anual`.

### Sección 1. Identificación de la campaña

1. `Año de campaña`
   - numérico

2. `Nombre de temporada (opcional)`
   - texto libre

3. `Observaciones`
   - texto libre
   - opcional

### Sección 2. Producción anual por cultivo

Esta sección se renderiza desde `especies_cultivos_agricolas.json` y muestra tarjetas con checkbox + cantidad + unidad.

Campos por cada cultivo:

1. `Seleccionar cultivo`
   - checkbox

2. `Cantidad`
   - numérico

3. `Unidad`
   - ha
   - m2
   - plantas
   - kg
   - ton

### Opciones de cultivos cargadas hoy por el sistema

#### Categoría CEREALES

- Alpiste
- Amaranto
- Arroz
- Avena (grano seco)
- Cebada Cervecera
- Centeno
- Chía
- Maíz
- Mijo
- Quínoa
- Sorgo
- Trigo Blanco
- Trigo Candeal
- Triticale
- Otros Cereales

#### Categoría OLEAGINOSAS

- Lino
- Lupino Dulce
- Lupino Amargo
- Maní
- Maravilla / Girasol
- Raps / Canola
- Soya

#### Categoría FORRAJERAS - GRAMÍNEAS

- Agropiro
- Avena forrajera sola
- Avena asociada
- Ballica anual
- Ballica bianual
- Ballica perenne / persistente
- Cebada forrajera (incluye silo)
- Centeno forrajero
- Falaris
- Festuca
- Fromental
- Maíz para silo
- Mijo forrajero
- Pasto Canario
- Pasto Miel
- Pasto Ovillo
- Raygrass inglés
- Raygrass italiano
- Trébol en mezcla graminácea
- Otros gramíneas anuales
- Otros gramíneas permanentes

#### Categoría FORRAJERAS - LEGUMINOSAS

- Alfalfa
- Arveja forrajera
- Arvejilla
- Haba forrajera
- Hualputra / Trébol rojo nativo
- Lotera / Alfalfa chilota
- Trébol Alejandrino
- Trébol Balansa
- Trébol Blanco
- Trébol Encarnado / Rojo
- Trébol Ladino
- Trébol Rosado
- Trébol Subterráneo
- Vicia
- Lupino forrajero

#### Categoría FORRAJERAS - CRUCÍFERAS Y OTROS

- Betarraga forrajera
- Col forrajera
- Nabo forrajero (incluye silo)
- Pimpinela
- Raps forrajero
- Topinambur forrajero
- Mezcla de forrajeras
- Otras forrajeras anuales
- Otras forrajeras permanentes

### Sección 3. Temporalidad

#### Campos base del schema

1. `Meses de operación`
   - 1
   - 2
   - 3
   - 4
   - 5
   - 6
   - 7
   - 8
   - 9
   - 10
   - 11
   - 12

2. `Meses de punta`
   - 1
   - 2
   - 3
   - 4
   - 5
   - 6
   - 7
   - 8
   - 9
   - 10
   - 11
   - 12

3. `Frecuencia de cosecha`
   - diaria
   - semanal
   - quincenal
   - mensual
   - por_evento

4. `Ventana máx. acopio orgánicos (días)`
   - numérico

5. `Ventana máx. acopio inorgánicos (días)`
   - numérico

#### Tabla dinámica de labores por mes

La vista hoy muestra todas las categorías cargadas en `labores_por_actividad.json`.

##### Categoría Cereales, oleaginosas y forrajeras

- Preparación de suelo
- Siembra
- Fertilización
- Control de malezas
- Control de plagas y enfermedades
- Riego
- Cosecha
- Postcosecha / limpieza
- Acopio y almacenamiento
- Transporte interno
- Mantención de maquinaria

##### Categoría Hortalizas

- Preparación de suelo
- Preparación de almácigos
- Transplante
- Fertilización
- Control de malezas
- Control de plagas y enfermedades
- Riego
- Cosecha
- Selección y clasificación
- Embalaje
- Almacenamiento refrigerado
- Transporte

##### Categoría Frutales

- Poda
- Raleo de frutos
- Fertilización
- Control de malezas
- Control de plagas y enfermedades
- Riego
- Cosecha
- Selección y clasificación
- Embalaje
- Almacenamiento en frío
- Transporte
- Mantención de huerto

##### Categoría Ganadería bovina

- Alimentación y suplementación
- Manejo de pastoreo
- Sanidad animal
- Manejo reproductivo
- Ordeña
- Manejo de terneros
- Limpieza de instalaciones
- Manejo de estiércol
- Transporte de animales

##### Categoría Avicultura

- Recepción de aves
- Alimentación
- Control ambiental
- Sanidad aviar
- Recolección de huevos
- Clasificación de huevos
- Limpieza de galpones
- Manejo de cama
- Beneficio / faenamiento
- Transporte

##### Categoría Porcinos

- Alimentación
- Sanidad porcina
- Manejo reproductivo
- Manejo de lechones
- Engorda
- Limpieza de instalaciones
- Manejo de purines
- Transporte de animales

##### Categoría Acuicultura

- Siembra de alevines/semillas
- Alimentación
- Control de calidad de agua
- Sanidad acuícola
- Limpieza de redes/jaulas
- Cosecha
- Procesamiento primario
- Manejo de mortalidad
- Transporte

##### Categoría Default

- Recepción de materias primas
- Procesamiento
- Transformación
- Envasado/Embalaje
- Almacenamiento
- Control de calidad
- Limpieza y sanitización
- Transporte
- Mantención de equipos

Cada labor se marca por mes:

- Ene
- Feb
- Mar
- Abr
- May
- Jun
- Jul
- Ago
- Sep
- Oct
- Nov
- Dic

### Sección 4. Insumos/consumos anuales

1. `Diésel (L/año)`
   - numérico

2. `Bencina (L/año)`
   - numérico

3. `Electricidad (kWh/año)`
   - numérico
   - opcional

4. `Agua de riego (m³/año)`
   - numérico
   - opcional

5. `Fertilizantes (kg/año)`
   - numérico

6. `Fitosanitarios (L/año)`
   - numérico

7. `Cal/enmiendas (kg/año)`
   - numérico
   - opcional

### Sección 5. Residuos cuantificados

#### Campos directos del schema

1. `Otro peligroso (descripción)`
   - texto libre
   - opcional

2. `Cantidad otro peligroso`
   - numérico
   - opcional

3. `Unidad otro peligroso`
   - kg
   - L
   - unidades
   - opcional

#### Tarjetas dinámicas de residuos por labor

La vista muestra tarjetas por sector y labor. Cada tarjeta pregunta:

1. `¿Genera este residuo?`
   - Sí genero
   - No genero

Opciones actuales cargadas desde `matriz_residuos.json`:

##### Cereales, oleaginosas y forrajeras

Labor `preparacion_suelo`
- Restos vegetales (rastrojo)
- Plásticos mulch

Labor `siembra`
- Envases de semillas

Labor `fertilizacion`
- Envases de fertilizantes
- Big bags

Labor `control_malezas`
- Envases de herbicidas

Labor `control_plagas`
- Envases de agroquímicos

Labor `cosecha`
- Residuos de cosecha
- Embalajes de campo

Labor `postcosecha`
- Polvo y tierra
- Granos de descarte

Labor `acopio`
- Sacos deteriorados

Labor `mantencion_maquinaria`
- Aceites y lubricantes usados
- Filtros usados
- Neumáticos fuera de uso

##### Hortalizas

Labor `preparacion_almacigos`
- Bandejas de almácigo
- Sustrato usado

Labor `transplante`
- Macetas plásticas

Labor `fertilizacion`
- Envases de fertilizantes

Labor `control_plagas`
- Envases de agroquímicos

Labor `riego`
- Cintas de riego usadas

Labor `cosecha`
- Vegetales de descarte
- Cajas de campo

Labor `seleccion_clasificacion`
- Vegetales de rechazo

Labor `embalaje`
- Cartón de embalaje
- Plásticos de embalaje
- Mallas y redes

##### Frutales

Labor `poda`
- Restos de poda

Labor `raleo`
- Frutos de raleo

Labor `control_plagas`
- Envases de agroquímicos

Labor `cosecha`
- Frutos de descarte
- Cajas de cosecha

Labor `seleccion_clasificacion`
- Frutos de rechazo

Labor `embalaje`
- Cartón de exportación
- Plásticos de embalaje
- Alvéolos plásticos

##### Ganadería bovina

Labor `alimentacion`
- Sacos de alimento
- Big bags

Labor `sanidad`
- Envases de productos veterinarios
- Material sanitario

Labor `ordena`
- Agua de lavado

Labor `limpieza_instalaciones`
- Envases de productos de limpieza

Labor `manejo_estiercol`
- Estiércol
- Cama de animales

##### Avicultura

Labor `alimentacion`
- Sacos de alimento

Labor `sanidad`
- Envases de productos veterinarios

Labor `limpieza_galpones`
- Envases de productos de limpieza

Labor `manejo_cama`
- Gallinaza

Labor `beneficio`
- Vísceras y despojos
- Plumas
- Sangre

Labor `clasificacion_huevos`
- Huevos de descarte
- Cartón de envases

##### Porcinos

Labor `alimentacion`
- Sacos de alimento

Labor `sanidad`
- Envases de productos veterinarios

Labor `limpieza_instalaciones`
- Envases de productos de limpieza

Labor `manejo_purines`
- Purines
- Estiércol porcino

##### Acuicultura

Labor `alimentacion`
- Sacos de alimento

Labor `limpieza_redes`
- Redes deterioradas
- Biofouling

Labor `procesamiento`
- Vísceras de pescado
- Espinas y esqueletos

Labor `manejo_mortalidad`
- Peces muertos

### Sección 6. Destino actual por flujo

El schema existe, pero hoy no trae campos declarados en `fields`.

### Sección 7. Logística y acondicionamiento

1. `¿Tiene área de acopio?`
   - Sí
   - No

2. `Tipo de área de acopio`
   - techada
   - intemperie
   - contenedor
   - otro

3. `¿Segregación en origen?`
   - Sí
   - No

4. `Envasado disponible`
   - sacos
   - bins
   - maxisacos
   - contenedor
   - otro

5. `Carga disponible`
   - manual
   - maquinaria
   - mixto

6. `Observaciones de logística`
   - texto libre
   - opcional

### Sección 8. Oferta valorizable

1. `¿Interesado en publicar oferta?`
   - Sí
   - No

2. `Flujos ofertables`
   - poda_rastrojo
   - descartes_cosecha
   - organico_proceso
   - plasticos_agricolas
   - envases_embalajes
   - madera_pallets
   - metales_chatarra
   - otro

3. `Volumen ofertable total (kg)`
   - numérico

4. `Meses de disponibilidad de oferta`
   - 1
   - 2
   - 3
   - 4
   - 5
   - 6
   - 7
   - 8
   - 9
   - 10
   - 11
   - 12

5. `Condiciones de la oferta`
   - texto libre
   - opcional

### Sección 9. Costos (anual)

1. `Costo gestión residuos (CLP/año)`
   - numérico

2. `Costo transporte residuos (CLP/año)`
   - numérico

3. `Multas/sanciones (CLP/año)`
   - numérico
   - opcional

---

## Observaciones técnicas relevantes

1. El botón `Completar Perfil Sectorial` sí guarda en base de datos.

2. El botón `Inscribir campaña anual` hoy no guarda en base desde `campana_sectorial_view`, aunque sí existe un set de modelos de campaña en `accounts/models.py`.

3. Para el caso `cultivo_plantas_perennes`, el sistema usa schema base `agricultura`.

4. El JSON `especies_cultivos_agricolas.json` que hoy usa la campaña no está alineado con un caso de frutales perennes como cítricos/aceitunas; contiene cereales, oleaginosas y forrajeras.

5. La vista de campaña también carga labores y residuos de múltiples categorías globales, no solo del establecimiento actual.

---

## Resumen ejecutivo

### Botón `Completar Perfil Sectorial`

- flujo activo y funcional
- formulario dinámico según sectorial
- persistencia real en `PerfilSectorial`

### Botón `Inscribir campaña anual`

- flujo visual activo
- formulario dinámico cargado desde schema + JSON
- no persiste todavía
- contiene inconsistencias funcionales para un establecimiento de frutales perennes
