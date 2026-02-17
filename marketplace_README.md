# Guía de replicación del flujo Marketplace

Este documento explica el flujo de uso del módulo Marketplace y cómo cualquier persona puede replicar el proceso en una instalación local.

## 1. Prerrequisitos
- Python 3.9.18
- PostgreSQL 12+
- pip
- virtualenv (opcional pero recomendado)

## 2. Instalación y configuración
1. Clona el repositorio:
   ```bash
   git clone <repository-url>
   cd agrosimbiotica
   ```
2. Crea un entorno virtual:
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```
3. Instala dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Configura variables de entorno en un archivo `.env`:
   ```
   SECRET_KEY=tu-secret-key-aqui
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   DATABASE_URL=postgres://usuario:password@localhost:5432/agrosimbiotica
   ```
5. Ejecuta migraciones:
   ```bash
   python manage.py migrate
   ```
6. Crea un superusuario:
   ```bash
   python manage.py createsuperuser
   ```
7. (Opcional) Carga datos iniciales:
   ```bash
   python manage.py loaddata initial_data.json
   ```
8. Ejecuta el servidor:
   ```bash
   python manage.py runserver
   ```


## 3. Modelos, formularios y funcionamiento del Marketplace

### Modelos principales

**OfertaResiduo**
- empresa: ForeignKey a EmpresaProfile
- establecimiento: ForeignKey a Establecimiento
- tipo: CharField (opciones personalizables)
- subtipo: CharField (opciones personalizables)
- descripcion: TextField
- cantidad: FloatField
- unidad: CharField (kg, ton, unidades, m3, L)
- estado_fisico: CharField
- restricciones: TextField
- observaciones: TextField
- fecha_publicacion: DateTimeField (auto)
- disponible: BooleanField

**DemandaResiduo**
- empresa: ForeignKey a EmpresaProfile
- establecimiento: ForeignKey a Establecimiento
- tipo: CharField (opciones personalizables)
- subtipo: CharField (opciones personalizables)
- descripcion: TextField
- requerimientos: TextField
- cantidad_minima: FloatField
- unidad: CharField (kg, ton, unidades, m3, L)
- observaciones: TextField
- fecha_publicacion: DateTimeField (auto)
- activa: BooleanField

### Formularios

**OfertaResiduoForm** y **DemandaResiduoForm** son ModelForms personalizados:
- El campo establecimiento se filtra según la empresa del usuario.
- Los campos tipo, subtipo y unidad usan opciones predefinidas.
- Incluyen todos los campos relevantes del modelo.

Campos en OfertaResiduoForm:
- establecimiento, tipo, subtipo, descripcion, cantidad, unidad, estado_fisico, restricciones, observaciones, disponible

Campos en DemandaResiduoForm:
- establecimiento, tipo, subtipo, descripcion, requerimientos, cantidad_minima, unidad, observaciones, activa

### Funcionamiento y flujo

1. Registro y autenticación de usuario.
2. Creación de empresa y establecimiento (EmpresaProfile y Establecimiento).
3. Publicación de ofertas y demandas:
   - Solo usuarios autenticados pueden crear, editar o eliminar sus propias publicaciones.
   - Al crear una oferta/demanda, el formulario filtra los establecimientos según la empresa del usuario.
   - Los campos tipo, subtipo y unidad son seleccionables.
   - Al guardar, se asocia la publicación a la empresa del usuario.
4. Listado y exploración:
   - Los usuarios ven sus propias publicaciones y las de otros.
   - Se pueden ver detalles de cada publicación.
5. Edición y eliminación:
   - Solo el propietario puede editar o eliminar sus publicaciones.
   - Se valida la pertenencia antes de permitir la acción.
6. Administración:
   - Los administradores pueden gestionar todas las publicaciones desde el panel admin.

### Replicación en otra plataforma

Para replicar este flujo en otra plataforma:
- Implementa modelos equivalentes para ofertas y demandas de residuos, con los mismos campos y relaciones.
- Crea formularios que filtren los establecimientos según la empresa del usuario y usen opciones predefinidas para tipo, subtipo y unidad.
- Asegura que solo el propietario pueda editar/eliminar sus publicaciones.
- Implementa vistas para crear, listar, ver detalle, editar y eliminar ofertas y demandas.
- Controla permisos y autenticación en cada acción.
- Permite a los administradores gestionar todas las publicaciones.

## 4. Estructura de URLs relevante

## 4. Estructura de URLs relevante
```
/marketplace/                - Página principal del marketplace
/marketplace/ofertas/        - Listado de ofertas
/marketplace/ofertas/crear/  - Crear nueva oferta
/marketplace/demandas/       - Listado de demandas
/marketplace/demandas/crear/ - Crear nueva demanda
```

## 5. Recomendaciones
- Utiliza el panel de administración para gestionar usuarios, empresas y publicaciones si eres superusuario
- Consulta la documentación interna y los archivos README para detalles técnicos

---

Para dudas técnicas, revisa el archivo README.md principal o contacta al responsable del proyecto.
