# Agrosimbiótica — Sistema de Diagnóstico de Sustentabilidad Agrobiodiversa (ASB)

> **Idioma / Language**: [Español](#) | [English](README_EN.md)

---

## ¿De qué se trata este proyecto?

**Agrosimbiótica** nació de una pregunta concreta: ¿cómo ayudar al sector agrícola chileno a entender, medir y mejorar su relación con los recursos que genera y descarta?

El sector agroalimentario en Chile produce enormes volúmenes de residuos orgánicos e inorgánicos —cáscaras, fibras, aguas de proceso, biomasa, envases, plásticos agrícolas— que en su mayor parte terminan en vertederos o simplemente se queman. Al mismo tiempo, otras empresas del mismo sector necesitan exactamente esos materiales como insumos. Existe un desajuste entre quienes tienen excedentes y quienes tienen necesidades. Agrosimbiótica existe para cerrar esa brecha.

La plataforma actúa como un **sistema nervioso de la economía circular agrícola**: conecta empresas, visibiliza flujos de materiales, evalúa madurez en sustentabilidad y facilita que los residuos de unos se conviertan en recursos de otros.

---

## Intención del proyecto

La intención central es **acelerar la transición del sector agrícola chileno hacia prácticas de economía circular**, partiendo del diagnóstico honesto de cada empresa.

No se trata de un sistema de cumplimiento normativo ni de certificación. Es una herramienta de **autoconocimiento productivo**: las empresas mapean lo que producen, identifican los residuos que generan en cada etapa de su cadena, se autoevalúan en dimensiones de sustentabilidad (gestión de residuos, cadena de valor, gobernanza, innovación, etc.) y reciben recomendaciones concretas para mejorar.

En paralelo, la plataforma construye inteligencia colectiva: al agregar datos de múltiples empresas, permite benchmarks sectoriales, visualización geográfica de infraestructura disponible y un marketplace donde los flujos de materiales se pueden articular de forma directa entre actores del sector.

El nombre **Agrosimbiótica** es deliberado: la simbiosis —la relación mutuamente beneficiosa entre organismos— es exactamente el modelo que se quiere replicar en el ecosistema productivo agrícola. Lo que es residuo para uno, es alimento para otro.

---

## Tabla de Contenidos

- [¿De qué se trata este proyecto?](#de-qué-se-trata-este-proyecto)
- [Intención del proyecto](#intención-del-proyecto)
- [Características Principales](#características-principales)
- [Arquitectura y Módulos](#arquitectura-y-módulos)
- [Tecnologías Utilizadas](#tecnologías-utilizadas)
- [Instalación y Configuración](#instalación-y-configuración)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Uso de la Aplicación](#uso-de-la-aplicación)
- [Despliegue](#despliegue)
- [Contribuir](#contribuir)
- [Licencia](#licencia)

---

## Descripción General

**Agrosimbiótica** es un sistema web construido en Django que permite a empresas del sector agrícola y agroalimentario chileno:

- Registrar perfiles empresariales y múltiples establecimientos con sus características productivas
- Caracterizar sus actividades económicas, especies producidas y calendarios de producción
- Diagnosticar y cuantificar los residuos generados en cada espacio operativo
- Autoevaluarse en dimensiones de sustentabilidad y obtener un nivel de madurez
- Comparar su desempeño con otras empresas del sector (benchmark)
- Publicar y explorar ofertas y demandas de residuos en un marketplace de economía circular
- Visualizar geográficamente la infraestructura de gestión de residuos, organizaciones gremiales, proyectos de inversión y elementos de gobernanza territorial

La aplicación está completamente localizada para Chile: clasificaciones económicas ISIC, regiones, comunas, sector agroalimentario chileno y zona horaria America/Santiago.

---

## Características Principales

### Gestión de Usuarios y Empresas
- Registro de usuarios (personas naturales y jurídicas)
- Soporte multi-empresa por usuario
- Gestión de perfiles de empresa con sector, actividades económicas y contactos
- Administración de múltiples establecimientos por empresa (casa matriz, plantas, bodegas, etc.)

### Caracterización Productiva
- Definición de actividades económicas por establecimiento
- Registro de especies/productos con cantidades anuales
- Creación de calendarios laborales de 12 meses (matriz de temporalidad)
- Derivación automática de residuos desde actividades productivas
- Gestión de ámbito de comercialización (local, nacional, internacional)

### Diagnóstico de Producción y Residuos
- Flujo de diagnóstico multi-etapa
- Registro de espacios operativos (campos, plantas, bodegas, laboratorios, etc.)
- Caracterización de generación de residuos por espacio
- Registro de prácticas de gestión de residuos
- Seguimiento de residuos peligrosos

### Sistema de Evaluación de Sustentabilidad
- Framework de cuestionarios multi-dimensionales
- Sistema de puntuación por dimensión y nivel de madurez general
- Análisis de benchmark comparando desempeño empresarial
- Recomendaciones personalizadas basadas en puntuaciones
- Historial de evaluaciones por establecimiento

### Marketplace de Economía Circular
- Listado público de ofertas y demandas de residuos
- Publicación de residuos disponibles (tipo, cantidad, estado, restricciones)
- Publicación de residuos necesarios (tipo, cantidad mínima, requisitos)
- Matching de oferta-demanda para valorización de residuos

### Inteligencia Geoespacial (Geovisor)
- Mapeo de ofertas productivas por empresa
- Mapeo de infraestructura de gestión de residuos con datos de capacidad
- Mapeo de organizaciones gremiales y su alcance territorial
- Mapeo de elementos de gobernanza (instituciones, programas, instrumentos)
- Mapeo de proyectos de inversión en economía circular e infraestructura
- Soporte GeoJSON para límites territoriales

---

## Arquitectura y Módulos

### Módulos Django

#### **accounts** - Gestión de Usuarios y Establecimientos
Maneja autenticación, perfiles empresariales y establecimientos múltiples con caracterización productiva y diagnósticos de residuos.

**Modelos principales:**
- `EmpresaProfile`: Perfil de empresa con sector, roles y actividades económicas
- `Establecimiento`: Ubicaciones múltiples por empresa
- `CaracterizacionProductiva`: Actividades productivas por establecimiento
- `EspecieProducida`: Especies/productos con cantidades
- `TemporalidadProductiva`: Matriz de 12 meses de labor
- `ResiduoDerivado`: Residuos auto-generados desde actividades
- `DiagnosticoProductivo`: Diagnóstico de producción y residuos
- `EspacioOperativo`: Espacios donde ocurren actividades
- `ResiduoGenerado`: Cuantificación de residuos
- `GestionResiduo`: Prácticas de manejo de residuos

#### **diagnostico** - Motor de Evaluación de Sustentabilidad
Sistema de cuestionarios para evaluar sustentabilidad empresarial con puntuaciones multi-dimensionales.

**Modelos principales:**
- `Dimension`: Categorías de evaluación
- `Pregunta`: Preguntas con tipos de respuesta flexibles
- `Cuestionario`: Sesiones de diagnóstico
- `Respuesta`: Respuestas del usuario
- `ResultadoDimension`: Puntuaciones por dimensión
- `ResultadoGeneral`: Nivel de madurez general

#### **marketplace** - Plataforma de Intercambio de Residuos
Conecta generadores de residuos con usuarios potenciales para economía circular.

**Modelos principales:**
- `OfertaResiduo`: Residuos disponibles para ofrecer
- `DemandaResiduo`: Residuos necesarios

#### **geovisor** - Capa de Inteligencia Geoespacial
Gestiona datos geográficos e institucionales de infraestructura.

**Modelos principales:**
- `OfertaEmpresa`: Ofertas productivas por empresa con clasificación económica
- `InfraestructuraResiduo`: Instalaciones de gestión de residuos
- `Gremio`: Asociaciones gremiales, cooperativas y organizaciones sectoriales
- `ElementoGobernanza`: Instituciones, programas e instrumentos regulatorios
- `ProyectoInversion`: Proyectos de inversión en economía circular e infraestructura

#### **home** - Página de Inicio
Punto de entrada para usuarios no autenticados.

---

## Tecnologías Utilizadas

### Backend
- **Django 5.2.6** - Framework web Python
- **Python 3.9.18** - Entorno de ejecución
- **PostgreSQL** - Base de datos (producción)
- **psycopg2-binary 2.9.9** - Adaptador PostgreSQL

### Servidor Web y Despliegue
- **Gunicorn 21.2.0** - Servidor HTTP WSGI
- **Vercel** - Plataforma de despliegue en la nube
- **WhiteNoise 6.6.0** - Servicio de archivos estáticos

### Librerías Adicionales
- **dj-database-url 2.1.0** - Configuración de base de datos desde URL

### Frontend
- Django Template Engine
- Bootstrap/CSS personalizado
- JavaScript para manejo dinámico de formularios
- Notificaciones toast

### Geoespacial
- JSONField para coordenadas (formato {lat, lng})
- Soporte GeoJSON para mapeo de polígonos/áreas

---

## Instalación y Configuración

### Prerrequisitos

- Python 3.9.18
- PostgreSQL 12+
- pip (gestor de paquetes Python)
- virtualenv (recomendado)

### Pasos de Instalación

1. **Clonar el repositorio**
   ```bash
   git clone <repository-url>
   cd agrosimbiotica
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**

   Crear archivo `.env` en la raíz del proyecto:
   ```
   SECRET_KEY=tu-secret-key-aqui
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   DATABASE_URL=postgres://usuario:password@localhost:5432/agrosimbiotica
   ```

5. **Ejecutar migraciones**
   ```bash
   python manage.py migrate
   ```

6. **Crear superusuario**
   ```bash
   python manage.py createsuperuser
   ```

7. **Cargar datos iniciales (opcional)**
   ```bash
   python manage.py loaddata initial_data.json  # Si existe
   ```

8. **Ejecutar servidor de desarrollo**
   ```bash
   python manage.py runserver
   ```

9. **Acceder a la aplicación**
   - Aplicación: http://localhost:8000/
   - Panel de admin: http://localhost:8000/admin/

---

## Estructura del Proyecto

```
agrosimbiotica/
├── accounts/                 # Gestión de usuarios, empresas y establecimientos
│   ├── migrations/
│   ├── templates/           # Templates de cuentas
│   ├── models.py           # Modelos de empresa, establecimiento, caracterización
│   ├── views.py            # Vistas de CRUD
│   ├── forms.py            # Formularios Django
│   └── urls.py             # Rutas de accounts
├── diagnostico/             # Sistema de evaluación de sustentabilidad
│   ├── migrations/
│   ├── templates/
│   ├── models.py           # Modelos de dimensión, pregunta, cuestionario
│   ├── views.py
│   └── urls.py
├── marketplace/             # Plataforma de intercambio de residuos
│   ├── migrations/
│   ├── templates/
│   ├── models.py           # Modelos de oferta/demanda
│   ├── views.py
│   └── urls.py
├── geovisor/               # Inteligencia geoespacial
│   ├── migrations/
│   ├── models.py           # Modelos geográficos
│   └── admin.py
├── home/                    # Página de inicio
│   ├── templates/
│   ├── views.py
│   └── urls.py
├── agrosimbiotica/         # Configuración del proyecto
│   ├── settings.py         # Configuración Django
│   ├── urls.py             # Rutas principales
│   └── wsgi.py
├── staticfiles/            # Archivos estáticos (producción)
├── templates/              # Templates base compartidos
├── manage.py               # Utilidad de línea de comandos Django
├── requirements.txt        # Dependencias Python
├── runtime.txt             # Versión de Python para Vercel
├── vercel.json             # Configuración Vercel
├── build_files.sh          # Script de build para Vercel
└── README.md               # Este archivo
```

---

## Uso de la Aplicación

### Flujo de Trabajo Principal

1. **Registro y Autenticación**
   - Registrar cuenta de usuario (persona natural o jurídica)
   - Iniciar sesión

2. **Crear Perfil de Empresa**
   - Ingresar datos de empresa (razón social, sector, roles)
   - Definir actividades económicas (códigos ISIC)
   - Establecer contacto empresarial

3. **Registrar Establecimientos**
   - Crear establecimientos (casa matriz, plantas, bodegas, etc.)
   - Definir ubicación geográfica (región, provincia, comuna)
   - Especificar tipo operativo

4. **Caracterización Productiva**
   - Seleccionar actividades económicas por establecimiento
   - Registrar especies/productos producidos
   - Crear matriz de temporalidad (12 meses)
   - Revisar residuos derivados automáticamente

5. **Diagnóstico de Producción y Residuos**
   - Iniciar diagnóstico productivo
   - Registrar espacios operativos
   - Caracterizar residuos generados
   - Documentar prácticas de gestión de residuos

6. **Evaluación de Sustentabilidad**
   - Completar cuestionario de diagnóstico
   - Revisar puntuaciones por dimensión
   - Analizar benchmark con otras empresas
   - Leer recomendaciones personalizadas

7. **Marketplace de Economía Circular**
   - Publicar ofertas de residuos disponibles
   - Publicar demandas de residuos necesarios
   - Explorar marketplace para matching

8. **Visualización Geoespacial**
   - Explorar mapa de infraestructura de residuos
   - Visualizar proyectos de inversión
   - Identificar organizaciones gremiales cercanas
   - Revisar elementos de gobernanza regional

---

## Estructura de URLs

```
/                                    - Página de inicio
/admin/                              - Panel de administración Django
/accounts/                           - Gestión de usuarios y empresas
  /usuario/                          - Operaciones de perfil de usuario
  /empresa/                          - CRUD de empresas
  /establecimiento/                  - CRUD de establecimientos
  /caracterizacion/                  - Caracterización productiva
/diagnostico/                        - Evaluaciones de sustentabilidad
  /historico/                        - Historial de evaluaciones
  /dimensiones/                      - Gestión de dimensiones
/marketplace/                        - Intercambio de residuos
  /ofertas/                          - Ofertas de residuos
  /demandas/                         - Demandas de residuos
```

---

## Despliegue

### Despliegue en Vercel

El proyecto está configurado para despliegue en Vercel:

1. **Configurar variables de entorno en Vercel**
   - `SECRET_KEY`
   - `DEBUG=False`
   - `ALLOWED_HOSTS=.vercel.app,tu-dominio.com`
   - `DATABASE_URL` (PostgreSQL en la nube)

2. **Conectar repositorio a Vercel**
   - Importar proyecto desde GitHub/GitLab
   - Vercel detectará automáticamente la configuración desde `vercel.json`

3. **Build y Despliegue**
   - Vercel ejecutará `build_files.sh` automáticamente
   - Los archivos estáticos se servirán vía WhiteNoise

### Despliegue Manual

1. **Configurar servidor de producción**
   ```bash
   # Instalar dependencias
   pip install -r requirements.txt

   # Configurar variables de entorno
   export SECRET_KEY="..."
   export DEBUG=False
   export DATABASE_URL="..."

   # Ejecutar migraciones
   python manage.py migrate

   # Recolectar archivos estáticos
   python manage.py collectstatic --noinput
   ```

2. **Ejecutar con Gunicorn**
   ```bash
   gunicorn agrosimbiotica.wsgi:application --bind 0.0.0.0:8000
   ```

3. **Configurar Nginx como proxy reverso** (recomendado)

---

## Configuraciones Especiales

### Internacionalización
- **Idioma**: Español (es-cl) - Español chileno
- **Zona horaria**: America/Santiago - Zona horaria chilena
- Todo el texto de cara al usuario está en español

### Autenticación
- `LOGIN_URL`: 'login' (accounts:login_usuario)
- `LOGIN_REDIRECT_URL`: Redirige a 'usuarios:perfil_empresa' si existe empresa
- `LOGOUT_REDIRECT_URL`: 'home:index'

### Base de Datos
- **Clave primaria por defecto**: BigAutoField (soporta grandes datasets)
- **Uso de JSONField**: Para almacenar códigos de actividad, coordenadas geográficas
- **Campos de auditoría**: `fecha_creacion` y `fecha_actualizacion` en la mayoría de modelos

### Seguridad
- Middleware de seguridad Django habilitado
- Protección CSRF activa
- Opciones X-Frame para prevención de clickjacking
- Autenticación basada en sesiones

---

## Clasificaciones y Enumeraciones

### Sectores Productivos
Agrícola, Manufactura, Minas, Energía, Construcción, Comercio, Turismo, Gastronomía, Transporte, Servicios

### Roles Empresariales
Extracción primaria, Productor, Packing, Industrial, Acopio, Logística, Distribuidor, Comercializador, Usuario final, Gestor de residuos, entre otros

### Macrosectores
11 categorías según clasificación económica chilena (ISIC)

### Tipos de Residuos (25+)
Desde orgánicos hasta peligrosos (baterías, aceites, químicos) y electrónicos

### Tipos de Gestión
Reutilización, reciclaje, compostaje, valorización energética, vertedero, almacenamiento temporal, etc.

---

## Contribuir

1. Fork el proyecto
2. Crear rama de feature (`git checkout -b feature/nueva-caracteristica`)
3. Commit de cambios (`git commit -m 'Agregar nueva característica'`)
4. Push a la rama (`git push origin feature/nueva-caracteristica`)
5. Abrir Pull Request

---

## Licencia

[Especificar licencia aquí]

---

## Contacto

Para preguntas o soporte, contactar a Maru

---

## Agradecimientos

Este sistema ha sido desarrollado para apoyar al sector agrícola chileno en la transición hacia prácticas sostenibles y economía circular.
