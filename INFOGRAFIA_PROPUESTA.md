# Agrosimbiótica — Base para Infografías
### Documento técnico-narrativo para propuesta de financiamiento

> Uso: base de contenido para diseño de infografías, diagramas y materiales visuales  
> Audiencia: evaluadores de financiamiento, directivos, socios estratégicos

---

## 1. CONCEPTO CENTRAL — UNA FRASE

> **"Agrosimbiótica convierte los datos productivos del agro en decisiones de economía circular: lo que hoy es residuo, mañana es recurso."**

---

## 2. EL PROBLEMA QUE RESUELVE

El sector agroalimentario chileno enfrenta tres brechas que ninguna plataforma existente resuelve de forma integrada:

| Brecha | Dimensión | Consecuencia |
|---|---|---|
| **Invisibilidad del residuo** | Una empresa no sabe qué residuos genera, en qué volumen ni cuándo | El residuo termina en vertedero por defecto |
| **Desconexión entre actores** | Quien genera un residuo no sabe quién lo necesita | Se pierde valor económico y ambiental recuperable |
| **Sin inteligencia sectorial** | No existe un espejo en que una empresa pueda compararse con su sector | Cada empresa "reinventa la rueda" en gestión sostenible |

---

## 3. FLUJO GENERAL DE LA PLATAFORMA

```
EMPRESA INGRESA
      │
      ▼
┌─────────────────────┐
│  MÓDULO 1           │  ← La empresa declara quién es y qué produce
│  CARACTERIZACIÓN    │     Actividades, especies, temporalidad, residuos
│  PRODUCTIVA         │     → genera el perfil de datos base
└────────┬────────────┘
         │ alimenta con datos
         ▼
┌─────────────────────┐
│  MÓDULO 2           │  ← La empresa responde cuestionario de sustentabilidad
│  DIAGNÓSTICO DE     │     Evaluación multi-dimensional
│  SUSTENTABILIDAD    │     → genera puntaje, nivel de madurez, recomendaciones
└────────┬────────────┘
         │ expone perfil y residuos
         ▼
┌─────────────────────┐
│  MÓDULO 3           │  ← La empresa publica lo que sobra / busca lo que necesita
│  MARKETPLACE        │     Oferta y demanda de residuos
│  ECONOMÍA CIRCULAR  │     → conecta actores, cierra ciclos de materiales
└────────┬────────────┘
         │ geolocaliza actores e infraestructura
         ▼
┌─────────────────────┐
│  MÓDULO 4           │  ← El territorio se vuelve legible
│  GEOVISOR           │     Mapas de infraestructura, gremios, gobernanza,
│  TERRITORIAL        │     proyectos de inversión
│                     │     → inteligencia territorial para decisiones
└─────────────────────┘
         │
         ▼
   CAPA DE IA + ML    ←  Corre sobre todos los módulos, de forma transversal
   (AUTOMATIZACIÓN)       Aprende, predice, recomienda, conecta, escala
```

---

## 4. LOS 4 MÓDULOS EN DETALLE

---

### MÓDULO 1 — CARACTERIZACIÓN PRODUCTIVA
**"El sistema nervioso de la empresa agrícola"**

#### ¿Qué es?
Es el proceso de onboarding inteligente: la empresa registra su identidad productiva completa. No solo "qué produce", sino cómo, cuándo, con qué infraestructura y qué genera como consecuencia.

#### ¿Qué captura?

**Perfil de empresa**
- Razón social, sector, rol en la cadena (productor, packing, industrial, logístico, gestor...)
- Actividades económicas (clasificación ISIC oficial)
- Establecimientos múltiples (casa matriz, plantas, bodegas, predios)

**Perfil sectorial por establecimiento**
- Según el tipo de actividad, el sistema asigna un perfil específico:
  - `Agrícola`: superficie total, sistema productivo, certificaciones, infraestructura, prácticas de separación de residuos
  - `Ganadero`: tipo y cantidad de animales, manejo de efluentes
  - `Forestal`: superficie, especies, manejo
  - `Pesca / Acuicultura`: volúmenes de desembarque, sistema de cultivo
  - `Servicios agrícolas`: maquinaria, personal

**Campaña agrícola anual**
- Actividad por establecimiento y año
- Especies producidas con volúmenes y superficies
- Temporalidad: matriz `especie × 12 meses` (siembra → cosecha)
- Labores: qué se hace en cada mes del año

**Derivación automática de residuos**
- A partir de las labores declaradas, el sistema propone los residuos esperados (con código LER)
- La empresa solo confirma o descarta
- Resultado: inventario de residuos con periodicidad, volumen estimado, código oficial

#### Datos producidos por este módulo
- Perfil productivo estructurado por sector
- Mapa de temporalidad (qué se genera y cuándo)
- Inventario de residuos potenciales
- Comercialización: mercado local / nacional / internacional

#### Relación con otros módulos
- → Diagnóstico: provee el contexto productivo para contextualizar las preguntas
- → Marketplace: los residuos derivados son candidatos directos a publicarse como oferta
- → Geovisor: la localización del establecimiento y su oferta productiva se mapean
- → IA/ML: los datos de temporalidad y tipos de residuo son el input del modelo predictivo

---

### MÓDULO 2 — DIAGNÓSTICO DE SUSTENTABILIDAD
**"El espejo de la empresa"**

#### ¿Qué es?
Un sistema de cuestionarios multi-dimensionales que evalúa el nivel de madurez de la empresa en sustentabilidad. No mide si cumple una norma: mide qué tan lejos o cerca está de prácticas óptimas en cada dimensión de su operación.

#### ¿Cómo funciona?

**Estructura del diagnóstico**
1. La empresa selecciona el establecimiento a evaluar
2. Responde el cuestionario organizado por **dimensiones** (ej: gestión de residuos, eficiencia energética, cadena de valor, gobernanza, innovación)
3. Cada pregunta tiene opciones con valor numérico
4. Al completar, el sistema calcula puntaje por dimensión y puntaje total
5. Se asigna un **nivel de madurez**: Incipiente / Intermedio / Avanzado
6. Se presenta un resumen visual con el perfil de la empresa

**Outputs del diagnóstico**
- Puntaje por dimensión (gráfico de radar)
- Nivel de madurez general (semáforo)
- Benchmarking: posición relativa respecto al promedio del sector
- Recomendaciones personalizadas por dimensión
- Reporte PDF descargable

#### Relación con otros módulos
- ← Caracterización: el perfil sectorial da contexto al diagnóstico
- → Marketplace: las brechas detectadas en el diagnóstico sugieren qué residuos publicar o buscar
- → Geovisor: el nivel de madurez se puede visualizar geográficamente por zona / sector
- → IA/ML: los resultados históricos de diagnósticos entrenan el motor de recomendaciones

---

### MÓDULO 3 — MARKETPLACE DE ECONOMÍA CIRCULAR
**"La bolsa de valor de los residuos agrícolas"**

#### ¿Qué es?
Un sistema de encuentro entre empresas que generan residuos y empresas que pueden aprovecharlos como insumos. No es solo un tablero de anuncios: el sistema entiende el perfil de ambas partes y puede proponer matches proactivos.

#### ¿Cómo funciona?

**Publicación de oferta de residuo**
- Tipo de residuo (catálogo alineado con matriz_residuos y código LER)
- Subtipo y descripción
- Cantidad disponible y unidad (kg, ton, m³, L)
- Estado físico
- Restricciones o condiciones
- Disponibilidad temporal (estacional/permanente)
- Empresa y establecimiento de origen

**Publicación de demanda de residuo**
- Tipo de residuo requerido
- Cantidad mínima
- Requerimientos de calidad
- Empresa y establecimiento receptor

**Vista del marketplace**
- Lista pública de ofertas y demandas activas
- Vista separada: mis publicaciones / publicaciones de terceros
- Filtros por tipo, región, cantidad, disponibilidad

**Mecanismo de conexión**
- Formulario de contacto por publicación
- Notificación a publicador cuando hay interés
- Registro de expresiones de interés

#### Relación con otros módulos
- ← Caracterización: los residuos derivados confirmados se pueden publicar con un clic
- ← Diagnóstico: las brechas de gestión orientan qué buscar en el marketplace
- → Geovisor: las publicaciones del marketplace se mapean geográficamente
- → IA/ML: el motor de matching cruza oferta/demanda por tipo, volumen, ubicación y estacionalidad

---

### MÓDULO 4 — GEOVISOR TERRITORIAL
**"El mapa vivo del ecosistema agrícola circular"**

#### ¿Qué es?
Una capa de inteligencia territorial que hace visible lo que normalmente está disperso e invisible: dónde está la infraestructura de gestión de residuos, quiénes son los actores institucionales, qué proyectos de inversión se están ejecutando y dónde están las empresas del marketplace.

#### ¿Qué capas contiene?

**Capa 1 — Oferta productiva**
- Ubicación de empresas registradas en la plataforma
- Tipo de producto o servicio que ofrecen
- Clasificación económica (macrosector / sectorial / actividad)

**Capa 2 — Infraestructura de residuos**
- Vertederos, rellenos sanitarios, plantas de transferencia
- Plantas de valorización, centros de acopio, plantas de compostaje
- Tipos de residuo aceptados, capacidad, estado (activo / proyectado / cerrado)

**Capa 3 — Gremios y organizaciones**
- Asociaciones, cooperativas, federaciones, cámaras del sector
- Número de asociados, ámbito territorial (GeoJSON)
- Información de contacto y vinculación sectorial

**Capa 4 — Gobernanza territorial**
- Instituciones públicas activas en el sector (SAG, CONAF, MMA, INDAP...)
- Programas con territorio de acción
- Instrumentos normativos vigentes
- Mesas de gobernanza locales / regionales / nacionales

**Capa 5 — Proyectos de inversión**
- Proyectos en economía circular, energía renovable, infraestructura productiva
- Estado (idea / diseño / ejecución / finalizado)
- Financiamiento (público / privado / mixto)
- Monto estimado y área de influencia

#### Relación con otros módulos
- ← Caracterización: localiza establecimientos y perfiles en el mapa
- ← Marketplace: geolocaliza publicaciones activas (dónde está el residuo disponible)
- ← Diagnóstico: visualiza niveles de madurez por zona geográfica
- → IA/ML: las distancias entre actores son input del modelo de matching logístico

---

## 5. RELACIONES ENTRE MÓDULOS — MATRIZ DE FLUJO DE DATOS

```
                    MÓDULO 1          MÓDULO 2          MÓDULO 3          MÓDULO 4
                  CARACTERIZACIÓN    DIAGNÓSTICO       MARKETPLACE        GEOVISOR
                  ────────────────   ────────────────  ────────────────   ────────────────
MÓDULO 1      →       —             Contexto para      Residuos           Localiza
CARACTERIZ.           —             las preguntas      derivados →        establecimientos
                      —             del cuestionario   publicaciones      y ofertas

MÓDULO 2      →   Perfil base         —               Brechas →          Nivel de madurez
DIAGNÓSTICO       para evaluar        —               sugiere qué        visible por
                  con contexto        —               buscar/ofrecer     región/sector

MÓDULO 3      →   Residuos            Tipos de          —                Publicaciones
MARKETPLACE       confirmados         gestión            —                mapeadas
                  sugieren perfil     informan            —                geográficamente

MÓDULO 4      →   Infraestructura    Contexto de        Distancia a        —
GEOVISOR          cercana influye    gobernanza         infraestructura     —
                  en perfil          regional           como variable       —
```

Los 4 módulos comparten una base de datos común. Las relaciones son bidireccionales y en tiempo real.

---

## 6. CAPA DE IA Y ML — AUTOMATIZACIÓN E INTELIGENCIA

**Posición en la arquitectura:** transversal a los 4 módulos, corre sobre los datos acumulados de todas las empresas.

La diferencia entre una plataforma de registro y una plataforma inteligente es esta capa. Sin ella, Agrosimbiótica es un formulario sofisticado. Con ella, se convierte en un sistema que aprende, predice y actúa.

---

### 6.1 MOTOR DE RECOMENDACIONES PERSONALIZADAS

**¿Qué hace?**
Después del diagnóstico, en lugar de mostrar un puntaje sin contexto, el sistema genera una lista concreta de acciones de mejora, ordenadas por impacto potencial, adaptadas al perfil específico de esa empresa.

**¿Cómo funciona?**
```
INPUT
  Puntaje por dimensión de la empresa
  Perfil sectorial (tipo de actividad, tamaño, región)
  Historial de diagnósticos anteriores
  Empresa similar con mejor puntaje en esa dimensión
       │
       ▼
MODELO
  Filtrado colaborativo: "empresas similares a la tuya que mejoraron en X hicieron Y"
  Reglas de priorización por impacto ambiental vs. esfuerzo de implementación
  Contexto geográfico: qué infraestructura está disponible cerca
       │
       ▼
OUTPUT
  Lista priorizada de recomendaciones específicas
  "Tienes compostaje interno pendiente. 3 empresas similares en tu región lo implementaron
   y mejoraron su puntaje de gestión orgánica de 42% a 78% en un ciclo"
```

**Valor:** convierte el diagnóstico en hoja de ruta accionable, no en informe archivado.

---

### 6.2 MATCHING INTELIGENTE EN EL MARKETPLACE

**¿Qué hace?**
El sistema no espera que el usuario encuentre su contraparte: propone activamente qué oferta encaja con qué demanda, considerando múltiples variables simultáneamente.

**¿Cómo funciona?**
```
VARIABLES DE MATCHING
  Tipo de residuo              → compatibilidad técnica
  Volumen ofertado vs. requerido → compatibilidad cuantitativa
  Estacionalidad               → compatibilidad temporal (matriz de 12 meses)
  Distancia entre actores      → viabilidad logística
  Estado físico del residuo    → requisitos del receptor
  Historial de transacciones   → confiabilidad del actor
       │
       ▼
MODELO
  Scoring de compatibilidad multi-variable
  Penalización por distancia logística excesiva
  Bonus por coincidencia temporal (residuo disponible cuando se necesita)
       │
       ▼
OUTPUT
  Ranking de mejores matches para cada publicación
  Alerta automática: "Hay una empresa a 12 km que necesita exactamente lo que publicas"
  Predicción: "En marzo tendrás excedente de biomasa. 2 empresas en tu zona la demandan en ese mes"
```

**Valor:** convierte el marketplace de tablero pasivo en sistema proactivo de economía circular.

---

### 6.3 PREDICCIÓN DE GENERACIÓN DE RESIDUOS

**¿Qué hace?**
A partir de la matriz de temporalidad registrada, predice cuándo y cuánto residuo generará cada empresa, permitiendo anticipar la oferta antes de que ocurra.

**¿Cómo funciona?**
```
INPUT
  Campaña agrícola declarada (especies × meses)
  Labores registradas en temporalidad productiva
  Historial de campañas anteriores
  Datos climáticos regionales (estacionalidad)
       │
       ▼
MODELO
  Serie de tiempo por tipo de residuo y mes
  Ajuste por variabilidad climática histórica
  Corrección con datos reales de la campaña anterior
       │
       ▼
OUTPUT
  Calendario de residuos proyectado para los próximos 12 meses
  "En mayo-junio generarás aproximadamente 8 ton de biomasa de poda de manzano"
  Pre-publicación automática sugerida en el marketplace con la fecha proyectada
```

**Valor:** anticipa la oferta, mejora la planificación logística del receptor y reduce el tiempo entre generación y valorización.

---

### 6.4 BENCHMARK SECTORIAL INTELIGENTE

**¿Qué hace?**
Compara el desempeño de cada empresa con su grupo de referencia real (mismo sector, tamaño similar, misma región), mostrando no solo dónde está parada sino qué brecha debe cerrar para llegar al siguiente nivel.

**¿Cómo funciona?**
```
INPUT
  Resultados de diagnóstico de todas las empresas (anonimizados)
  Segmentación por: sector productivo + tamaño + región
       │
       ▼
MODELO
  Cálculo de percentil por dimensión dentro del grupo de referencia
  Identificación del perfil "empresa líder" en cada dimensión
  Detección de dimensiones donde la empresa está muy por debajo del promedio
       │
       ▼
OUTPUT
  "En gestión de residuos orgánicos, estás en el percentil 35 de tu sector.
   Las empresas del percentil 75 hacen compostaje interno y tienen gestor autorizado."
  Mapa de calor: dimensiones críticas vs. dimensiones de ventaja
```

**Valor:** hace que el diagnóstico sea un instrumento de mejora continua, no una foto única.

---

### 6.5 AGENTE VIRTUAL DE ONBOARDING Y ACOMPAÑAMIENTO

**¿Qué hace?**
Un asistente conversacional integrado en la plataforma que guía a la empresa a través del proceso de caracterización, responde dudas sobre el diagnóstico y explica los resultados en lenguaje natural.

**Capacidades del agente**

| Capacidad | Descripción |
|---|---|
| Guía de caracterización | Explica qué información ingresar en cada campo, con ejemplos por sector |
| Interpretación de resultados | "Tu puntaje de 42% en gestión de residuos sólidos significa que..." |
| Orientación normativa | Informa sobre regulaciones aplicables (Ley de Residuos, RETC, RDA) |
| Sugerencia proactiva | "Noté que no tienes gestor autorizado. Hay 3 gestores en tu región registrados" |
| FAQ técnico | Responde preguntas sobre el proceso de caracterización o el marketplace |

**Arquitectura del agente**
```
USUARIO hace pregunta o acción en la plataforma
       │
       ▼
MÓDULO DE CONTEXTO
  Perfil de la empresa (sector, región, nivel de completitud)
  Paso actual del flujo (onboarding / diagnóstico / marketplace)
  Historial de interacciones anteriores
       │
       ▼
LLM + BASE DE CONOCIMIENTO AGROSIMBIÓTICA
  Documentación técnica del proceso
  Catálogo de residuos y normativa
  Respuestas validadas por dominio
       │
       ▼
RESPUESTA CONTEXTUALIZADA
  En lenguaje natural, en español chileno
  Con acciones sugeridas dentro de la plataforma
```

**Valor:** reduce la fricción de adopción, elimina el abandono por confusión en el onboarding y democratiza el acceso a conocimiento técnico normativo para empresas sin equipo especializado.

---

## 7. ARQUITECTURA CONCEPTUAL COMPLETA

```
╔══════════════════════════════════════════════════════════════════════╗
║                        AGROSIMBIÓTICA                               ║
║                   Plataforma de Economía Circular Agrícola          ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐ ║
║  │  MÓDULO 1     │  │  MÓDULO 2     │  │  MÓDULO 3     │  │  MÓDULO 4   │ ║
║  │               │  │               │  │               │  │             │ ║
║  │ CARACTERIZA-  │  │ DIAGNÓSTICO   │  │ MARKETPLACE   │  │  GEOVISOR   │ ║
║  │ CIÓN          │  │               │  │               │  │             │ ║
║  │ PRODUCTIVA    │  │ SUSTENTABI-   │  │ ECONOMÍA      │  │ TERRITORIAL │ ║
║  │               │  │ LIDAD         │  │ CIRCULAR      │  │             │ ║
║  │ Quién soy     │  │ Qué tan bien  │  │ Qué ofrezco   │  │ Dónde estoy │ ║
║  │ Qué produzco  │  │ lo hago       │  │ Qué necesito  │  │ Quién más   │ ║
║  │ Qué genero    │  │               │  │               │  │ está cerca  │ ║
║  └───────┬───────┘  └───────┬───────┘  └───────┬───────┘  └─────┬───────┘ ║
║          │                  │                  │                │         ║
║          └──────────────────┴──────────────────┴────────────────┘         ║
║                                      │                                    ║
║                                      ▼                                    ║
║  ╔════════════════════════════════════════════════════════════════╗        ║
║  ║              CAPA DE INTELIGENCIA ARTIFICIAL                  ║        ║
║  ║                                                               ║        ║
║  ║  [Motor de recomendaciones]  [Matching de marketplace]        ║        ║
║  ║  [Predicción de residuos]    [Benchmark sectorial]            ║        ║
║  ║  [Agente virtual]                                             ║        ║
║  ╚════════════════════════════════════════════════════════════════╝        ║
╠══════════════════════════════════════════════════════════════════════╣
║                    BASE DE DATOS UNIFICADA (PostgreSQL)              ║
║          Empresas · Establecimientos · Campañas · Residuos           ║
║          Diagnósticos · Marketplace · Geodatos                       ║
╚══════════════════════════════════════════════════════════════════════╝
```

---

## 8. CÓMO LA IA PERMITE ESCALAR LA SOLUCIÓN

Sin IA, cada empresa requiere asesoría manual para interpretar sus datos. Con IA, la plataforma escala sin incrementar costo por usuario.

| Sin IA (modelo actual) | Con IA (modelo objetivo) |
|---|---|
| La empresa recibe un puntaje y lo interpreta sola | El sistema genera un plan de acción personalizado |
| El marketplace requiere búsqueda activa | El sistema notifica oportunidades proactivamente |
| El diagnóstico es una foto estática | El sistema monitorea evolución y alerta regresiones |
| Se necesita un agrónomo para interpretar los residuos | El agente explica en lenguaje natural |
| Cada empresa procesa sus datos de forma aislada | El sistema aprende del conjunto y mejora para todos |
| Escala lineal: más empresas = más soporte manual | Escala exponencial: más datos = mejor inteligencia |

---

## 9. USUARIOS Y ACTORES

| Actor | Cómo usa la plataforma |
|---|---|
| **Empresa agrícola / agroindustrial** | Caracteriza su producción, diagnostica su sustentabilidad, publica residuos |
| **Empresa receptora de residuos** | Busca insumos en el marketplace, establece contacto con proveedores |
| **Gestor de residuos autorizado** | Se registra en el geovisor como infraestructura disponible |
| **Gremio / Asociación** | Visibiliza su representación territorial en el geovisor |
| **Institución pública** (SAG, MMA, INDAP) | Consulta datos agregados, planifica inversión territorial |
| **Administrador Agrosimbiótica** | Gestiona usuarios, carga datos del geovisor, administra cuestionarios |

---

## 10. PROPUESTA DE VALOR POR ACTOR

**Para la empresa:**
- Conoce exactamente qué residuos genera y cuándo
- Recibe un diagnóstico honesto con recomendaciones accionables
- Encuentra compradores para sus residuos y proveedores para sus necesidades
- Se compara con su sector sin exposición de datos sensibles

**Para el ecosistema:**
- Visibiliza flujos de materiales que hoy son invisibles
- Crea nuevas conexiones entre actores del mismo sector
- Genera datos sectoriales agregados que hoy no existen

**Para el Estado / tomadores de decisión:**
- Inteligencia territorial sobre dónde faltan infraestructura y gobernanza
- Datos de base para diseñar instrumentos de fomento y regulación
- Métricas de impacto de políticas públicas en economía circular

---

## 11. MÉTRICAS DE IMPACTO POTENCIAL

| Métrica | Indicador |
|---|---|
| Residuos visibilizados | Toneladas declaradas en la plataforma vs. estimado sectorial |
| Matches realizados | N° transacciones de valorización facilitadas |
| Empresas evaluadas | N° diagnósticos completados por sector y región |
| Nivel de madurez | Evolución del puntaje promedio sectorial entre campañas |
| Reducción de vertedero | % de residuos declarados que migran de "disposición final" a "valorización" |
| Adopción | N° empresas activas / N° empresas objetivo por sector |

---

## 12. STACK TECNOLÓGICO (REFERENCIAS PARA INFOGRAFÍAS TÉCNICAS)

| Capa | Tecnología |
|---|---|
| Backend | Python / Django |
| Base de datos | PostgreSQL |
| Mapas | GeoDjango + Leaflet.js |
| API | Django REST Framework |
| IA/ML | Python (scikit-learn, transformers) + modelos LLM para agente |
| Infraestructura | Docker + Nginx + Gunicorn |
| Despliegue | Vercel (actual) → escalable a AWS / GCP |

---

*Documento base para diseño de infografías — Agrosimbiótica 2026*
