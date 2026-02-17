
# Estructura y funcionamiento de los módulos del proyecto

Este documento describe la función y organización de los principales módulos del proyecto, para facilitar la comprensión y el mantenimiento del código.

## Estructura general

El proyecto está organizado en varios módulos (carpetas), cada uno correspondiente a una aplicación Django independiente, además de archivos de configuración y utilidades en la raíz.


### Módulos principales y submódulos

- **accounts/**: Gestión de usuarios, autenticación, perfiles y formularios relacionados. Incluye:
	- Modelos para usuarios, empresas y establecimientos.
	- Formularios personalizados (incluyendo caracterización productiva).
	- Scripts de carga de datos en `fixtures/`.
	- Vistas especializadas en `views_caracterizacion.py`.
	- Comandos de administración en `management/commands/`.
	- Migraciones y utilidades.

- **asb_diagnostico/**: Configuración principal del proyecto Django. Contiene:
	- Archivos de configuración global (`settings.py`, `urls.py`, `wsgi.py`, `asgi.py`).
	- Documentación y scripts de despliegue (`docker_setup.txt`, `requirements.txt`).
	- Explicaciones y guías en subcarpetas.

- **diagnostico/**: Funcionalidad para diagnósticos productivos:
	- Modelos y formularios para diagnósticos y resultados.
	- Vistas para gestión de diagnósticos.
	- Migraciones, templates y utilidades.

- **geovisor/**: Visualización geográfica y gestión de datos espaciales:
	- Modelos y vistas para mapas y datos georreferenciados.
	- Integración con datos espaciales y visualización en el frontend.

- **home/**: Página de inicio y vistas generales del sitio:
	- Lógica y plantillas para portada y secciones informativas.
	- Recursos estáticos y templates propios.

- **marketplace/**: Módulo de mercado y transacciones:
	- Modelos para ofertas y demandas de residuos.
	- Formularios personalizados para publicación y gestión.
	- Vistas para crear, listar, editar, eliminar y detallar publicaciones.
	- Templates y recursos estáticos propios.
	- Gestión de oportunidades (matching) y permisos.

### Otros directorios y archivos relevantes

- **static/** y **style/**: Archivos estáticos globales (CSS, JS, imágenes).
- **staticfiles/**: Salida de archivos estáticos recolectados para producción.
- **templates/**: Plantillas HTML compartidas entre aplicaciones.
- **manage.py**: Script principal para la gestión del proyecto Django (migraciones, servidor, etc.).
- **requirements.txt**: Lista de dependencias del proyecto.
- **README.md**, **README_EN.md**, **marketplace_README.md**: Documentación general y específica de módulos.
- **docker-compose.yml**, **Dockerfile**: Archivos para despliegue con Docker.
- **init_data.sh**, **init_data.ps1**: Scripts para inicialización de datos.
- **vercel_build.py**, **vercel.json**: Configuración para despliegue en Vercel.

## Funcionamiento general

### Otros directorios y archivos relevantes

- **static/** y **style/**: Archivos estáticos como hojas de estilo CSS y JavaScript.
- **templates/**: Plantillas HTML compartidas entre las aplicaciones.
- **manage.py**: Script principal para la gestión del proyecto Django (migraciones, servidor, etc.).
- **requirements.txt**: Lista de dependencias del proyecto.
- **README.md**: Documentación general del proyecto.

## Funcionamiento general

Cada módulo sigue la estructura estándar de Django:
- `models.py`: Define las estructuras de datos y relaciones en la base de datos.
- `views.py`: Lógica de negocio y controladores de las rutas.
- `forms.py`: Formularios personalizados para la entrada de datos.
- `urls.py`: Rutas específicas del módulo.
- `admin.py`: Configuración de la administración de Django para los modelos del módulo.
- `migrations/`: Archivos de migración de la base de datos.
- `templates/` y `static/`: Recursos específicos del módulo.


## Flujo de trabajo

1. El usuario interactúa con la interfaz web (plantillas en `templates/` y recursos en `static/`).
2. Las vistas (`views.py` y archivos especializados) procesan las solicitudes, utilizando formularios y modelos según sea necesario.
3. Los datos se almacenan o consultan en la base de datos a través de los modelos (`models.py`).
4. Los resultados se devuelven al usuario mediante las plantillas.
5. Los administradores pueden gestionar datos y usuarios desde el panel de administración.
6. Scripts y comandos personalizados permiten la carga y gestión avanzada de datos.

---

Para más detalles sobre cada módulo, consulta la documentación interna o los archivos README específicos de cada carpeta si existen. Si el módulo tiene subcarpetas como `fixtures/`, `management/commands/` o `static/`, revisa su contenido para utilidades adicionales.

---

Para más detalles sobre cada módulo, consulta la documentación interna o los archivos README específicos de cada carpeta si existen.