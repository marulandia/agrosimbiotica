# Hoja de Ruta Técnica — Agrosimbiótica
### Análisis de estado y brechas para plataforma operativa, funcional y segura

> Documento generado: marzo 2026  
> Dirigido a: equipo técnico de desarrollo  
> Propósito: identificar brechas críticas, vulnerabilidades y trabajo pendiente antes del lanzamiento productivo

---

## Índice

1. [Estado general del proyecto](#1-estado-general-del-proyecto)
2. [Vulnerabilidades de seguridad críticas](#2-vulnerabilidades-de-seguridad-críticas)
3. [Configuración de producción faltante](#3-configuración-de-producción-faltante)
4. [Funcionalidades incompletas o en stub](#4-funcionalidades-incompletas-o-en-stub)
5. [Protección y privacidad de datos](#5-protección-y-privacidad-de-datos)
6. [Infraestructura y despliegue](#6-infraestructura-y-despliegue)
7. [Testing y calidad de código](#7-testing-y-calidad-de-código)
8. [Datos, análisis e inteligencia](#8-datos-análisis-e-inteligencia)
9. [Integración y APIs](#9-integración-y-apis)
10. [Hoja de ruta por prioridad](#10-hoja-de-ruta-por-prioridad)
11. [Resumen de estado por módulo](#11-resumen-de-estado-por-módulo)

---

## 1. Estado general del proyecto

El proyecto tiene una **base sólida en diseño de modelos y flujos de usuario**, con lógica de negocio nontrivial implementada (caracterización productiva, campaña agrícola, diagnóstico multi-dimensión). Sin embargo, el código actual es **código de desarrollo**: funciona en local pero no está en condiciones de recibir usuarios reales.

| Área | Estado |
|---|---|
| Modelos de datos | ✅ Bien estructurados, relaciones correctas |
| Flujos de usuario (accounts, diagnóstico) | 🟡 Implementados pero con brechas de seguridad |
| Marketplace | 🟡 Funcional básico, incompleto y con bugs de seguridad |
| Geovisor | ❌ Módulo vacío, sin implementación |
| Seguridad de autenticación | 🔴 Configuración de dev en producción |
| Autorización (quién puede hacer qué) | 🔴 Vulnerabilidades IDOR activas |
| Tests | ❌ Cero tests en todo el proyecto |
| Configuración de producción | 🔴 `DEBUG=True` hardcodeado |
| Email / notificaciones | ❌ No configurado |
| Manejo de archivos (media) | ❌ No configurado |
| Reportes PDF | ❌ Modelo existe, sin implementación |
| Benchmark / análisis | ❌ Modelos existen, sin lógica |
| Legal / privacidad | ❌ Sin política de privacidad ni términos |

---

## 2. Vulnerabilidades de seguridad críticas

Estas son las brechas que exponen datos de usuarios o permiten acciones no autorizadas. Deben resolverse **antes de cualquier despliegue con usuarios reales**.

---

### 2.1 `DEBUG = True` hardcodeado en settings

**Archivo:** `asb_diagnostico/settings.py` línea 31

```python
# Estado actual — PELIGROSO
DEBUG = True
```

**Problema:** En modo `DEBUG`, Django expone trazas completas de error con variables de entorno, configuración de base de datos y código fuente a cualquier visitante que provoque un error. Es la brecha más grave que puede tener una aplicación Django en producción.

**Solución:**
```python
DEBUG = os.environ.get('DJANGO_DEBUG', 'False') == 'True'
```

---

### 2.2 Secret key con valor inseguro como fallback

**Archivo:** `asb_diagnostico/settings.py` línea 28

```python
# Estado actual — PELIGROSO
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'django-insecure-l#+kd7am6#^d0r!6...')
```

**Problema:** Si la variable de entorno no está definida (error de configuración en producción), Django corre con una clave públicamente conocida. Esto permite falsificar cookies de sesión, firmas CSRF y tokens de cualquier tipo.

**Solución:** Si la variable no está definida, la app debe fallar explícitamente al inicio, no degradarse silenciosamente:
```python
SECRET_KEY = os.environ['DJANGO_SECRET_KEY']  # Sin fallback
```

---

### 2.3 IDOR — Cualquier usuario puede responder el diagnóstico de otro (Insecure Direct Object Reference)

**Archivo:** `diagnostico/views.py` — función `responder_pregunta`

**Problema:** La vista recibe un `cuestionario_id` en la URL pero **nunca verifica que ese cuestionario pertenezca al usuario autenticado**. Un usuario malintencionado puede responder o manipular el diagnóstico de cualquier empresa simplemente cambiando el número en la URL.

```python
# Estado actual — VULNERABLE
@login_required
def responder_pregunta(request, cuestionario_id, pregunta_id):
    cuestionario = get_object_or_404(Cuestionario, id=cuestionario_id)
    # No hay verificación de ownership aquí
```

**Solución:**
```python
cuestionario = get_object_or_404(
    Cuestionario,
    id=cuestionario_id,
    establecimiento__empresa__user=request.user  # verificar ownership
)
```

Lo mismo aplica a `resumen_diagnostico` y `eliminar_cuestionario`.

---

### 2.4 IDOR — Cualquier usuario puede eliminar la oferta de residuos de otro

**Archivo:** `marketplace/views.py` — función `eliminar_oferta`

```python
# Estado actual — VULNERABLE
@login_required
def eliminar_oferta(request, pk):
    oferta = get_object_or_404(OfertaResiduo, pk=pk)
    if request.method == 'POST':
        oferta.delete()  # Sin verificar que oferta.empresa pertenece al usuario
```

No hay verificación de que `oferta.empresa` corresponde al usuario logueado. Cualquier usuario autenticado puede eliminar ofertas ajenas.

---

### 2.5 Sin protección contra fuerza bruta en login

**Archivo:** `accounts/views.py` — función `login_usuario`

No hay límite de intentos de login fallidos. Un atacante puede hacer miles de intentos de contraseña sin bloqueos ni captchas.

**Solución:** Instalar `django-ratelimit` o `django-axes` y configurar bloqueo tras N intentos fallidos.

---

### 2.6 Logout sin protección CSRF (GET request)

**Archivo:** `accounts/urls.py`

El logout como GET request (enlace simple) es vulnerable a ataques CSRF que cierran la sesión del usuario sin su intención. El logout debe requerir POST con token CSRF.

---

### 2.7 Credenciales hardcodeadas en docker-compose

**Archivo:** `docker-compose.yml`

```yaml
environment:
  POSTGRES_DB: agrodb
  POSTGRES_USER: agro
  POSTGRES_PASSWORD: REMOVIDO  # Contraseña débil hardcodeada en el repo
```

Estas credenciales están en el repositorio en texto plano y son trivialmente adivinables.

---

### 2.8 Cabeceras de seguridad HTTP no configuradas

El `settings.py` no tiene configuradas las cabeceras de seguridad estándar para producción:

```python
# Ninguna de estas está configurada:
SECURE_SSL_REDIRECT = True          # Redirigir HTTP → HTTPS
SECURE_HSTS_SECONDS = 31536000      # HTTP Strict Transport Security
SECURE_CONTENT_TYPE_NOSNIFF = True  # Prevenir MIME sniffing
SESSION_COOKIE_SECURE = True        # Cookies solo por HTTPS
CSRF_COOKIE_SECURE = True           # CSRF cookie solo por HTTPS
SECURE_BROWSER_XSS_FILTER = True    # Filtro XSS en navegadores viejos
X_FRAME_OPTIONS = 'DENY'            # Prevenir clickjacking
```

---

### 2.9 Print statements en código de producción

**Archivo:** `marketplace/views.py` líneas 69-72

```python
print("Empresas del usuario logueado:", list(empresas))
print("Establecimientos asociados:", list(user_empresa.establecimientos.all()))
```

Los prints exponen datos internos en logs del servidor y deben reemplazarse por `logger.debug(...)`.

---

### 2.10 Excepción interna expuesta al usuario

**Archivo:** `accounts/views.py` — función `crear_empresa`

```python
except Exception as e:
    messages.error(request, f"Error inesperado: {e}")  # Expone traceback al usuario
```

Esto puede revelar rutas de archivo, nombres de variables y detalles del sistema al usuario final.

---

## 3. Configuración de producción faltante

### 3.1 MEDIA_ROOT y MEDIA_URL no configurados

El modelo `Reporte` en `diagnostico/models.py` usa `FileField(upload_to='reportes/')`, pero `settings.py` no define `MEDIA_ROOT` ni `MEDIA_URL`. Cualquier intento de subir o servir archivos fallará silenciosamente en producción.

**Configuración requerida:**
```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```
Y en `urls.py`:
```python
from django.conf import settings
from django.conf.urls.static import static
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

### 3.2 Backend de email no configurado

No existe ninguna configuración de email en `settings.py`. Esto impide:
- Reset de contraseña (flujo estándar de Django requiere email)
- Verificación de cuenta al registrarse
- Notificaciones del marketplace
- Cualquier comunicación transaccional

**Configuración mínima requerida:**
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ.get('EMAIL_HOST')
EMAIL_PORT = os.environ.get('EMAIL_PORT', 587)
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = 'Agrosimbiótica <no-reply@agrosimbiotica.cl>'
```

---

### 3.3 Flujo de recuperación de contraseña ausente

Django incluye vistas de reset de contraseña listas para usar (`PasswordResetView`, `PasswordResetConfirmView`) pero no están registradas en ningún `urls.py`. Un usuario que olvida su contraseña no tiene forma de recuperar el acceso.

---

### 3.4 Verificación de email al registrarse

La función `crear_usuario` registra y loguea al usuario inmediatamente sin verificar el email. Esto permite crear cuentas con emails falsos o de terceros.

---

### 3.5 Sin logging estructurado para producción

Solo existe el objeto `logger` en `accounts/views.py`. No hay configuración de `LOGGING` en `settings.py` para producción: ningún log de errores persistente, sin alertas, sin auditoría de acceso.

---

### 3.6 Incompatibilidad de versiones Python entre archivos

- `Dockerfile`: `FROM python:3.12`
- `runtime.txt`: `python-3.9.18`
- `requirements.txt`: especificado para Python 3.9

Esto puede generar comportamientos distintos entre desarrollo local, Docker y Vercel.

---

## 4. Funcionalidades incompletas o en stub

### 4.1 Módulo Geovisor — completamente vacío

**Archivos:** `geovisor/views.py`, `geovisor/admin.py`

```python
# geovisor/views.py — estado actual
from django.shortcuts import render
# Create your views here.
```

El módulo `geovisor` tiene modelos ricos (OfertaEmpresa, InfraestructuraResiduo, Gremio, ElementoGobernanza, ProyectoInversion) pero:
- No tiene `urls.py` → no está registrado en el sistema de rutas
- `views.py` está vacío → no hay ninguna vista
- `django.contrib.gis` está comentado esperando GDAL → mapas interactivos no funcionan
- No hay integración con ninguna librería de mapas (Leaflet, Mapbox, etc.)
- No hay endpoints GeoJSON para servir los datos

---

### 4.2 Módulo Diagnóstico — scoring y resultados parcialmente implementados

**Problema:** Los modelos `ResultadoDimension`, `ResultadoGeneral`, `Recomendacion`, `RecomendacionPersonalizada`, `AnalisisBenchmark` existen en el código pero **no se utilizan en ninguna vista**.

El cálculo de puntaje actual en `resumen_diagnostico` es ad hoc e inline, no persiste los resultados en base de datos. Cada vez que se muestra el resumen se recalcula todo desde cero con lógica hardcodeada:

```python
# Lógica actual — no escalable
if puntaje_total < 33:
    nivel_madurez = 'Incipiente'
elif puntaje_total < 66:
    nivel_madurez = 'Intermedio'
else:
    nivel_madurez = 'Avanzado'
```

No hay ponderación por dimensión, no se guardan `ResultadoDimension` ni `ResultadoGeneral`, el benchmark no tiene lógica real.

---

### 4.3 Generación de reportes PDF no implementada

El modelo `Reporte` existe con `FileField` pero no hay ninguna vista que genere un PDF, no hay librería PDF instalada (`reportlab`, `weasyprint`, `xhtml2pdf`) y `MEDIA_ROOT` no está configurado.

---

### 4.4 Sistema de recomendaciones personalizadas no implementado

Según el diseño, después del diagnóstico se deben generar recomendaciones por dimensión según el puntaje. Los modelos `Recomendacion` y `RecomendacionPersonalizada` existen pero no hay población de datos, no hay lógica de asociación y no aparecen en ninguna vista.

---

### 4.5 Marketplace — subtipos de residuos son placeholders

**Archivo:** `marketplace/models.py`

```python
SUBTIPO_CHOICES = [
    ("subtipo1", "Subtipo 1"),  # Placeholder sin valor real
    ("subtipo2", "Subtipo 2"),
    ("subtipo3", "Subtipo 3"),
]
```

Los subtipos de residuos en `OfertaResiduo` y `DemandaResiduo` son valores placeholder que no corresponden a ninguna taxonomía real de residuos agrícolas. Se necesita un catálogo de residuos alineado con la matriz de residuos existente en `accounts/static/data/matriz_residuos.json`.

---

### 4.6 Sin sistema de contacto ni mensajería entre actores del marketplace

El marketplace permite publicar ofertas y demandas pero no tiene mecanismo para que un interesado contacte al publicador. No hay:
- Formulario de contacto por publicación
- Sistema de mensajería interno
- Notificación al publicador cuando alguien muestra interés
- Registro de expresiones de interés

---

### 4.7 Sin paginación en listas del marketplace

Las vistas `lista_ofertas` y `lista_demandas` retornan **todos los registros** sin paginación. Con 1.000+ publicaciones esto degradará el rendimiento y hace inutilizable la interfaz.

---

### 4.8 Sin búsqueda ni filtros en el marketplace

No hay filtros por tipo de residuo, región, cantidad, ni búsqueda libre en las listas del marketplace.

---

## 5. Protección y privacidad de datos

### 5.1 Sin política de privacidad ni términos de servicio

La plataforma recolecta datos personales (nombre, email, teléfono, RUT implícito vía empresa, ubicación geográfica, información comercial sensible). No existe:
- Política de privacidad
- Términos y condiciones de uso
- Consentimiento informado al registrarse
- Aviso de cookies

Esto es un incumplimiento de la **Ley 19.628 de Protección de la Vida Privada** (Chile) y de normativas sectoriales aplicables. Antes de tener usuarios reales se requiere asesoría legal.

---

### 5.2 Sin consentimiento explícito para datos sensibles

Los datos productivos (especies, volúmenes, residuos generados, destino comercial) son **información comercial sensible** de las empresas. Se requiere:
- Consentimiento explícito sobre cómo se usan los datos agregados
- Claridad sobre si los datos se comparten (benchmark, estadísticas sectoriales)
- Opción de exclusión del benchmark

---

### 5.3 Sin anonimización para el benchmark

El benchmark compara el desempeño de una empresa contra el sector. Si hay pocas empresas registradas, los valores promedio pueden permitir inferir datos de competidores. Se necesita un mínimo de participantes (ej: n≥5) antes de mostrar comparaciones, y anonimización de los datos base.

---

### 5.4 Sin auditoría de acceso a datos sensibles

No hay registro de quién accedió a qué dato y cuándo. Para una plataforma que maneja información comercial sensible, se necesita un log de auditoría que permita detectar accesos no autorizados.

---

### 5.5 Sin encriptación de campos sensibles

Campos como datos de contacto, información de producción y coordenadas geográficas se almacenan en texto plano en la base de datos. Se recomienda encriptación a nivel de campo para datos especialmente sensibles (`django-encrypted-fields` o equivalente).

---

## 6. Infraestructura y despliegue

### 6.1 Sin separación de entornos (dev / staging / producción)

Hay un único `settings.py` que intenta servir todos los entornos. Se necesita:
```
asb_diagnostico/
  settings/
    base.py       # Configuración común
    development.py
    staging.py
    production.py
```

---

### 6.2 Sin healthcheck en Docker

```yaml
# docker-compose.yml — estado actual, sin healthcheck
web:
  build: .
  command: gunicorn ...
```

En producción, el orquestador necesita saber si el contenedor está vivo. Se necesita un endpoint `/health/` y `healthcheck` en `docker-compose.yml`.

---

### 6.3 Sin Nginx como proxy reverso en Docker

El `docker-compose.yml` expone Gunicorn directamente en el puerto 8000. En producción se necesita Nginx delante para:
- Terminar SSL/TLS
- Servir archivos estáticos y media directamente (no a través de Django)
- Rate limiting a nivel HTTP
- Compresión gzip

---

### 6.4 Sin estrategia de backup de base de datos

No hay ninguna configuración de backups automáticos del volumen PostgreSQL. Una pérdida de datos es irrecuperable sin backups.

---

### 6.5 Sin monitoreo de errores en producción

No hay integración con ninguna herramienta de monitoreo (Sentry, Rollbar, etc.). Los errores en producción serán invisibles hasta que un usuario reporte algo.

---

### 6.6 Sin CI/CD pipeline

No hay archivo de configuración de GitHub Actions, GitLab CI ni equivalente. Los despliegues son manuales. Se necesita:
- Pipeline que ejecute tests automáticamente en cada push
- Checks de seguridad automáticos
- Deploy automático a staging cuando pasa tests

---

### 6.7 Sin gestión de secretos

Las variables de entorno se manejan con un archivo `.env` que probablemente está en el repositorio (no hay `.gitignore` visible con evidencia clara de exclusión). En producción se necesita un gestor de secretos (AWS Secrets Manager, Vault, variables de entorno del proveedor cloud).

---

## 7. Testing y calidad de código

### 7.1 Cero tests en todo el proyecto

Todos los archivos `tests.py` en todos los módulos están vacíos:

```python
# accounts/tests.py — estado actual
from django.test import TestCase
# Create your tests here.
```

Esto aplica a `accounts`, `diagnostico`, `marketplace`, `home`, `geovisor`. El proyecto no tiene ninguna cobertura de tests. Esto hace que cualquier cambio sea potencialmente rompedor sin saberlo.

**Tests mínimos necesarios:**
- Tests de autenticación: registro, login, logout, reset de contraseña
- Tests de autorización: verificar que un usuario no puede acceder a datos de otro
- Tests de flujo de diagnóstico: crear cuestionario, responder preguntas, calcular resultado
- Tests de marketplace: crear oferta, verificar ownership en edición/eliminación
- Tests de modelos: validaciones de campos obligatorios

---

### 7.2 Sin linting ni formateo automatizado

No hay configuración de `flake8`, `black`, `isort` ni `pre-commit`. El código mezcla estilos (algunas vistas usan tabs, otras espacios; imports fuera de orden).

---

### 7.3 Imports desordenados y code smells

- `marketplace/views.py`: los imports (`from .models import ...`) están en la mitad del archivo, no al inicio
- Importaciones duplicadas en `diagnostico/views.py` (`from accounts.models import Establecimiento` aparece dos veces)
- Lógica de negocio compleja mezclada en vistas en lugar de estar en los modelos o en una capa de servicio

---

## 8. Datos, análisis e inteligencia

### 8.1 Sin lógica de benchmark implementada

El modelo `AnalisisBenchmark` existe pero no tiene:
- Lógica de cálculo (media, percentil, por sector)
- Vistas para mostrarlo
- Datos suficientes (requiere masa crítica de empresas)
- Anonimización (ver 5.3)

---

### 8.2 Sin exportación de datos

Las empresas no pueden exportar sus propios datos en ningún formato (CSV, Excel, PDF). Esto es un requerimiento básico de buenas prácticas de datos personales y de portabilidad.

---

### 8.3 Sin dashboard de administración analítico

El panel `/admin/` de Django existe pero no hay vistas de resumen para el administrador:
- Cuántas empresas registradas por sector
- Tasa de completado de diagnósticos
- Volúmenes de residuos declarados en el marketplace
- Actividad del geovisor

---

### 8.4 Sin estadísticas sectoriales agregadas

Una de las propuestas de valor de la plataforma es dar a las empresas contexto sectorial. Esto requiere:
- Calcular promedios por sector
- Identificar outliers
- Comparar campañas anuales

Nada de esto existe actualmente.

---

### 8.5 Sin validación de consistencia en datos de producción

El archivo `check_respuestas.py` y `fix_json.py` en la raíz sugieren que hubo problemas de consistencia en datos cargados. No hay validaciones a nivel de modelo (validators en Django) que prevengan datos inconsistentes.

---

## 9. Integración y APIs

### 9.1 Sin API REST

Toda la funcionalidad es solo accesible vía HTML. No hay API REST, lo que impide:
- Integración con sistemas externos (ERP, plataformas del SAG, CONAF, etc.)
- Desarrollo de una app móvil futura
- Importación/exportación programática de datos
- Integración con otras plataformas de economía circular

**Recomendación:** Django REST Framework (DRF) para exponer los módulos principales como API.

---

### 9.2 Sin integración con clasificación oficial de residuos

La plataforma tiene su propio `matriz_residuos.json` pero no está integrada con:
- Catálogo LER (Lista Europea de Residuos) — ya hay campos `ler_codigo` en los modelos pero sin lógica de lookup
- Declaración de residuos del MMA (Ministerio del Medio Ambiente de Chile)
- RETC (Registro de Emisiones y Transferencia de Contaminantes)

---

### 9.3 Sin integración con datos geográficos oficiales

El geovisor necesita capas base de:
- División político-administrativa de Chile (regiones, provincias, comunas) — como GeoJSON
- Infraestructura de gestión de residuos registrada en el MMA
- Catastro agrícola del SAG

---

### 9.4 Sin autenticación OAuth / SSO

Solo hay autenticación con usuario/contraseña propia. Para empresas, es habitual requerir integración con:
- Google Workspace / Microsoft 365 (SSO corporativo)
- ClaveÚnica (sistema de identidad digital del Gobierno de Chile)

---

## 10. Hoja de ruta por prioridad

### 🔴 Fase 0 — Crítico: antes de tener un solo usuario real

| # | Tarea | Responsable | Estimación |
|---|---|---|---|
| 0.1 | Mover `DEBUG` a variable de entorno, eliminar fallback de secret key | Backend | 2h |
| 0.2 | Agregar verificación de ownership en `responder_pregunta` y `resumen_diagnostico` | Backend | 4h |
| 0.3 | Agregar verificación de ownership en `eliminar_oferta` y `eliminar_demanda` | Backend | 2h |
| 0.4 | Configurar headers de seguridad HTTP en settings de producción | Backend | 3h |
| 0.5 | Configurar `MEDIA_ROOT`/`MEDIA_URL` | Backend | 1h |
| 0.6 | Eliminar credenciales hardcodeadas de `docker-compose.yml` | DevOps | 2h |
| 0.7 | Separar settings por entorno (base / dev / prod) | Backend | 4h |
| 0.8 | Configurar `django-axes` o `django-ratelimit` para proteger login | Backend | 3h |
| 0.9 | Eliminar `print()` de código de producción | Backend | 1h |
| 0.10 | Configurar logging estructurado para producción | Backend | 4h |

---

### 🟠 Fase 1 — Esencial: para una plataforma funcional completa

| # | Tarea | Responsable | Estimación |
|---|---|---|---|
| 1.1 | Configurar backend de email + flujo de recuperación de contraseña | Backend | 6h |
| 1.2 | Implementar verificación de email al registrarse | Backend | 8h |
| 1.3 | Registrar URLs de geovisor y crear vistas básicas | Backend | 1 día |
| 1.4 | Instalar GDAL/GeoDjango y configurar `django.contrib.gis` | DevOps + Backend | 1 día |
| 1.5 | Implementar mapa base con Leaflet + endpoints GeoJSON | Frontend | 3 días |
| 1.6 | Persistir `ResultadoDimension` y `ResultadoGeneral` al completar diagnóstico | Backend | 4h |
| 1.7 | Implementar `Recomendacion` y `RecomendacionPersonalizada` con lógica real | Backend | 2 días |
| 1.8 | Implementar generación de PDF de reporte de diagnóstico (WeasyPrint o ReportLab) | Backend | 2 días |
| 1.9 | Reemplazar subtipos placeholder del marketplace con catálogo real de residuos | Backend | 1 día |
| 1.10 | Implementar paginación en listas del marketplace | Backend | 3h |
| 1.11 | Implementar filtros y búsqueda en marketplace | Backend + Frontend | 1 día |
| 1.12 | Crear mecanismo de contacto entre actores del marketplace | Backend + Frontend | 2 días |
| 1.13 | Escribir tests unitarios para flujos críticos (auth, diagnóstico, marketplace) | Backend | 3 días |

---

### 🟡 Fase 2 — Importante: para escalar con seguridad

| # | Tarea | Responsable | Estimación |
|---|---|---|---|
| 2.1 | Implementar lógica real de benchmark con anonimización | Backend + Data | 3 días |
| 2.2 | Implementar exportación de datos a CSV/Excel por empresa | Backend | 1 día |
| 2.3 | Configurar Sentry para monitoreo de errores en producción | DevOps | 4h |
| 2.4 | Agregar Nginx como proxy reverso en docker-compose | DevOps | 4h |
| 2.5 | Configurar backups automáticos de PostgreSQL | DevOps | 4h |
| 2.6 | Implementar CI/CD con GitHub Actions (tests + deploy automático) | DevOps | 1 día |
| 2.7 | Configurar Redis + caché para vistas y sesiones | DevOps + Backend | 1 día |
| 2.8 | Implementar API REST básica con Django REST Framework | Backend | 3 días |
| 2.9 | Dashboard analítico para administradores | Backend + Frontend | 2 días |
| 2.10 | Alinear versión Python entre Dockerfile/runtime.txt/requirements | DevOps | 2h |

---

### 🔵 Fase 3 — Deseable: para una plataforma madura

| # | Tarea | Responsable | Estimación |
|---|---|---|---|
| 3.1 | Integración con ClaveÚnica (identidad digital Chile) | Backend | 1 semana |
| 3.2 | Integración con catálogo LER del MMA | Datos + Backend | 3 días |
| 3.3 | Capas de datos geoespaciales oficiales (SAG, MMA) | Datos + Backend | 1 semana |
| 3.4 | Sistema de notificaciones por email (marketplace, diagnóstico completado) | Backend | 2 días |
| 3.5 | Política de privacidad y términos de servicio (requiere asesoría legal) | Legal | Externa |
| 3.6 | Consentimiento informado y gestión de cookies (Ley 19.628) | Legal + Frontend | 1 semana |
| 3.7 | Encriptación de campos sensibles en base de datos | Backend | 2 días |
| 3.8 | Audit log de acceso a datos sensibles | Backend | 2 días |
| 3.9 | App móvil o PWA | Frontend | proyecto aparte |

---

## 11. Resumen de estado por módulo

```
accounts/        ✅ Funcional  🔴 Brechas seguridad  🟡 Falta email verification
                 🔴 IDOR en cuestionarios vinculados

diagnostico/     🟡 Flujo básico ok  ❌ Scoring no persiste
                 ❌ Benchmark sin implementar  ❌ PDF sin implementar
                 ❌ Recomendaciones sin implementar

marketplace/     🟡 CRUD básico funcional  🔴 IDOR en eliminar oferta
                 ❌ Subtipos placeholder  ❌ Sin contacto entre partes
                 ❌ Sin paginación ni filtros

geovisor/        ❌ Módulo vacío  ❌ Sin URLs  ❌ Sin vistas
                 ❌ GDAL/GeoDjango no instalado

home/            ✅ Funcional (página informativa básica)

settings/        🔴 DEBUG=True hardcodeado
                 🔴 Sin separación de entornos
                 🔴 Sin headers de seguridad
                 ❌ Sin email backend
                 ❌ Sin media config
                 ❌ Sin logging config

infrastructure/  ❌ Sin CI/CD  ❌ Sin backups
                 ❌ Sin Nginx  ❌ Sin monitoreo
                 🔴 Credenciales hardcodeadas

testing/         ❌ Cero tests en todo el proyecto

legal/           ❌ Sin política de privacidad
                 ❌ Sin términos de servicio
                 ❌ Sin cumplimiento Ley 19.628
```

---

## Stack tecnológico recomendado a agregar

| Necesidad | Paquete recomendado |
|---|---|
| Protección contra fuerza bruta | `django-axes` |
| Rate limiting | `django-ratelimit` |
| GIS / mapas | `django.contrib.gis` + `GDAL` + `Leaflet.js` |
| Generación PDF | `weasyprint` o `reportlab` |
| API REST | `djangorestframework` |
| Monitoreo errores | `sentry-sdk` |
| Caché / sesiones | `django-redis` + Redis |
| Tareas asíncronas / emails | `celery` + `redis` (broker) |
| Encriptación de campos | `django-encrypted-fields` |
| Testing | `pytest-django` + `factory-boy` |
| Linting / formato | `ruff` + `black` + `pre-commit` |

---

*Documento mantenido por el equipo Agrosimbiótica. Actualizar con cada sprint completado.*
