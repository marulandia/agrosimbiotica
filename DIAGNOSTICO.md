
# Módulo Diagnóstico: Modelos, Vistas, Configuración y Pipeline

Este documento explica el propósito, la estructura y el funcionamiento del módulo `diagnostico` dentro del proyecto, integrando todos los detalles necesarios para replicarlo en otro sistema Django.

---

## ¿Qué es el módulo Diagnóstico?

El módulo `diagnostico` gestiona los procesos de diagnóstico productivo en la plataforma. Permite recolectar, almacenar y analizar información relevante sobre usuarios, empresas o entidades para evaluar su situación productiva, identificar necesidades y proponer recomendaciones.

---

## Funcionalidades principales

- Registro, edición y eliminación de diagnósticos productivos (cuestionarios).
- Formularios dinámicos para la recolección de datos por dimensiones y preguntas.
- Almacenamiento y consulta de resultados, puntajes y recomendaciones.
- Generación y descarga de reportes.
- Visualización de histórico de diagnósticos por establecimiento.
- CRUD completo de dimensiones y preguntas (solo para administradores).
- Integración con otros módulos (usuarios, empresas, marketplace).

---

## MODELS (Modelos)

1. **Dimension**: Categoriza áreas a evaluar.
2. **Pregunta**: Preguntas asociadas a dimensiones, pueden ser de texto o de opción múltiple.
3. **OpcionPregunta**: Opciones para preguntas de tipo opción múltiple.
4. **Cuestionario**: Instancia de diagnóstico para un establecimiento, con fechas y estado.
5. **Respuesta**: Respuesta dada a una pregunta en un cuestionario.
6. **ResultadoDimension**: Puntaje obtenido en una dimensión específica.
7. **ResultadoGeneral**: Puntaje total del cuestionario.
8. **Reporte**: Archivo generado con los resultados.
9. **AnalisisBenchmark**: Análisis comparativo para una empresa.
10. **SesionDiagnostico**: Sesión activa de diagnóstico para una empresa.
11. **EventoActividad**: Eventos registrados durante una sesión.
12. **Recomendacion**: Texto de recomendación asociado a una dimensión.
13. **RecomendacionPersonalizada**: Relaciona recomendaciones con resultados de dimensión.
14. **ConfiguracionDiagnostico**: Parámetros configurables del diagnóstico.

> **Tip:** Usa `ForeignKey` para relaciones y `ordering` en `Meta` para el orden de presentación.

---

## Formularios

- **DimensionForm**: CRUD de dimensiones (admin).
- **CuestionarioForm**: Creación automática de cuestionarios.
- **RespuestaForm**: Permite responder preguntas (texto u opción múltiple).

---

## VIEWS (Vistas)

- **historial_establecimiento**: Muestra el historial de diagnósticos de los establecimientos del usuario.
- **diagnostico**: Landing page del módulo.
- **iniciar_diagnostico**: Selecciona establecimiento y crea un nuevo cuestionario.
- **responder_pregunta**: Permite responder preguntas, validando y guardando respuestas.
- **resumen_diagnostico**: Muestra el resumen del diagnóstico, puntajes y nivel de madurez.
- **eliminar_cuestionario**: Permite eliminar un diagnóstico si el usuario es dueño.
- **CRUD de dimensiones**: lista, detalle, crear, editar y eliminar dimensiones (solo admin).

> **Tip:** Usa decoradores como `@login_required` y `@permission_required` para restringir acceso.

---

## CONFIGURACIÓN Y ESTRUCTURA

1. **models.py**: Define la estructura de datos.
2. **views.py**: Implementa la lógica de negocio y flujo de usuario.
3. **forms.py**: Formularios para cuestionarios, respuestas y dimensiones.
4. **urls.py**: Rutas para cada vista.
5. **templates/diagnostico/**: Plantillas HTML para cada paso del flujo.
6. **Permisos**: Configura permisos en `admin.py` y usa decoradores en las vistas.
7. **Migrations**: Ejecuta `python manage.py makemigrations` y `migrate` para crear las tablas.
8. **static/**: Archivos estáticos (CSS, JS) relacionados con el módulo.
9. **migrations/**: Archivos de migración para la base de datos.

---

## PIPELINE (Flujo de usuario)

1. **Inicio**: El usuario accede al módulo diagnóstico.
2. **Selección de establecimiento**: Elige el establecimiento para el diagnóstico.
3. **Creación de cuestionario**: Se crea una instancia de `Cuestionario`.
4. **Respuestas**: El usuario responde preguntas, por pregunta o por dimensión.
5. **Validación**: El sistema valida que todas las preguntas requeridas estén respondidas.
6. **Resumen**: Se calcula el puntaje por dimensión y total, y se muestra el nivel de madurez.
7. **Reporte y recomendaciones**: Se pueden generar reportes y recomendaciones personalizadas.
8. **Historial**: El usuario puede consultar diagnósticos anteriores y eliminarlos si es necesario.

---

## URLs y vistas principales

- `/diagnostico/` — Landing del módulo
- `/diagnostico/iniciar/` — Iniciar diagnóstico para un establecimiento
- `/diagnostico/<cuestionario_id>/pregunta/<pregunta_id>/` — Responder preguntas secuencialmente
- `/diagnostico/<cuestionario_id>/resumen/` — Ver resumen y resultados
- `/diagnostico/dimensiones/` — Listar dimensiones (admin)
- `/diagnostico/dimensiones/crear/` — Crear dimensión (admin)
- `/diagnostico/dimensiones/<pk>/` — Detalle de dimensión y preguntas
- `/diagnostico/dimensiones/<pk>/editar/` — Editar dimensión (admin)
- `/diagnostico/dimensiones/<pk>/eliminar/` — Eliminar dimensión (admin)
- `/diagnostico/historico/` — Histórico de diagnósticos por establecimiento

---

## ¿Cómo replicar en otro proyecto?

1. Copia los modelos y registra en `admin.py`.
2. Copia las vistas y ajusta rutas en `urls.py`.
3. Crea los formularios necesarios en `forms.py`.
4. Replica las plantillas HTML en `templates/diagnostico/`.
5. Ajusta las relaciones de usuario/empresa según tu modelo.
6. Configura permisos y migraciones.
7. Prueba el flujo completo desde la creación hasta el resumen y reporte.

---

## Integración

El módulo puede interactuar con otros módulos del sistema, como:
- **accounts**: Para asociar diagnósticos a usuarios o empresas.
- **marketplace**: Para sugerir productos o servicios en función de los resultados del diagnóstico.

---

Para detalles técnicos, consulta los archivos fuente dentro de la carpeta `diagnostico/` o la documentación interna del proyecto. Si vas a replicar el módulo, revisa especialmente los modelos, formularios y vistas para adaptar la lógica de negocio y los permisos según tu plataforma.