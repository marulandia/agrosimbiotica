# Módulo de Usuarios (accounts)

Este documento describe el propósito, la estructura y el funcionamiento del módulo `accounts` dentro del proyecto.

## ¿Qué es el módulo de Usuarios?

El módulo `accounts` gestiona todo lo relacionado con los usuarios de la plataforma, incluyendo autenticación, registro, perfiles y permisos. Permite administrar tanto usuarios individuales como empresas, y define los roles y características de cada uno.


## Funcionalidades principales

- Registro y autenticación de usuarios (individuales y empresas).
- Gestión y edición de perfiles de usuario y empresa, incluyendo datos de contacto y ubicación.
- Formularios personalizados para registro, edición y caracterización productiva.
- Asignación de roles principales y secundarios, con opciones personalizables.
- Gestión de establecimientos asociados a empresas (creación, edición, detalle, listado).
- Carga masiva de usuarios, empresas y establecimientos mediante scripts y comandos de administración.
- Caracterización productiva: permite describir actividades, especies, temporalidad y residuos de la empresa.
- Integración con otros módulos (diagnóstico, marketplace) para asociar usuarios y empresas a funcionalidades avanzadas.

## Modelos principales

- **EmpresaProfile**: Perfil extendido de empresa, enlazado a un usuario. Incluye sector, macrosector, roles, actividades económicas, datos de contacto y ubicación.
- **Establecimiento**: Representa una sede, planta, bodega u otro tipo de establecimiento asociado a una empresa. Incluye tipo, dirección y relación con la empresa.
- **CaracterizacionProductiva, EspecieProducida, TemporalidadProductiva, ResiduoDerivado**: Modelos para caracterización productiva (qué produce, cuándo, cómo y residuos generados).

## Formularios

- **EmpresaForm**: Registro y edición de empresas, con campos personalizados y validaciones.
- **EstablecimientoForm**: Gestión de establecimientos asociados a empresas.
- Formularios de caracterización productiva (en forms_caracterizacion.py): permiten ingresar especies, temporalidad, residuos, etc.
- Formularios de autenticación y registro de usuario (UserRegisterForm, AuthenticationForm, etc.).

## Flujos y funcionamiento

1. Registro de usuario: el usuario se registra y puede crear una empresa asociada.
2. Edición de perfil: el usuario puede editar sus datos personales y los de la empresa.
3. Gestión de establecimientos: crear, editar, ver y listar establecimientos asociados a la empresa.
4. Caracterización productiva: el usuario describe actividades, especies, temporalidad y residuos de la empresa a través de formularios guiados.
5. Carga masiva: mediante comandos de administración, se pueden cargar usuarios, empresas y establecimientos desde scripts en fixtures/.
6. Integración: los usuarios y empresas pueden ser asociados a diagnósticos, marketplace y otras funcionalidades según su rol y permisos.

## Roles y permisos

- Roles principales y secundarios definidos en EmpresaProfile, con opciones como productor, industrial, logístico, gestor de residuos, etc.
- Permisos diferenciados para usuarios y administradores (gestión desde el panel admin).
- Validaciones para asegurar que solo el usuario dueño pueda editar su empresa o establecimientos.

## Carga masiva y administración

- Scripts en `accounts/fixtures/` permiten cargar usuarios, empresas y establecimientos ficticios.
- Comandos de administración en `accounts/management/commands/` ejecutan estos scripts fácilmente.
- Ejemplo: `python manage.py carga_usuarios`, `python manage.py carga_establecimientos`.

## Caracterización productiva

- Permite describir qué produce la empresa, cuándo y cómo lo hace, y qué residuos genera.
- Incluye vistas y formularios especializados en `views_caracterizacion.py` y `forms_caracterizacion.py`.
- Utiliza archivos de configuración JSON para especies, labores y residuos.

## Integración

El módulo de usuarios se integra con:
- **diagnostico**: Para asociar diagnósticos a usuarios, empresas y establecimientos.
- **marketplace**: Para gestionar la participación de usuarios y empresas en ofertas, demandas y transacciones comerciales.

## Estructura del módulo

- **models.py**: Modelos de usuario, empresa, establecimiento y caracterización productiva.
- **forms.py** y **forms_caracterizacion.py**: Formularios para registro, edición, caracterización y autenticación.
- **views.py** y **views_caracterizacion.py**: Lógica de negocio para registro, autenticación, edición, caracterización y gestión de establecimientos.
- **urls.py**: Rutas de acceso a las vistas del módulo.
- **admin.py**: Configuración de la administración de Django para gestionar usuarios, empresas y establecimientos.
- **fixtures/**: Scripts para la carga masiva de datos.
- **management/commands/**: Comandos para ejecutar scripts de carga masiva.
- **migrations/**: Archivos de migración para la base de datos.
- **templates/** y **static/**: Plantillas y recursos estáticos específicos del módulo.

## Flujo de trabajo típico

1. Un usuario se registra o inicia sesión en la plataforma.
2. Completa o edita su perfil personal o empresarial.
3. El sistema valida y almacena la información ingresada.
4. Los usuarios pueden ser asociados a empresas, diagnósticos, marketplace u otras funcionalidades según su rol.
5. Los administradores pueden gestionar usuarios, empresas y establecimientos desde el panel de administración.

---

Para detalles técnicos, consulta los archivos fuente dentro de la carpeta `accounts/` o la documentación interna del proyecto. Si vas a replicar el módulo, revisa especialmente los modelos, formularios, vistas y scripts de carga masiva para adaptar la lógica de negocio y los permisos según tu plataforma.

## Estructura del módulo

- **models.py**: Define los modelos de usuario, empresa y perfiles asociados, así como sus relaciones y atributos.
- **forms.py** y **forms_caracterizacion.py**: Formularios para el registro, edición y caracterización de usuarios y empresas.
- **views.py** y **views_caracterizacion.py**: Lógica de negocio para el registro, autenticación, edición de perfiles y caracterización.
- **urls.py**: Rutas de acceso a las vistas del módulo.
- **admin.py**: Configuración de la administración de Django para gestionar usuarios y empresas desde el panel de administración.
- **fixtures/**: Scripts para la carga masiva de datos de usuarios y empresas.
- **migrations/**: Archivos de migración para la base de datos.
- **templates/** y **static/**: Plantillas y recursos estáticos específicos del módulo.

## Flujo de trabajo típico

1. Un usuario se registra o inicia sesión en la plataforma.
2. Completa o edita su perfil personal o empresarial.
3. El sistema valida y almacena la información ingresada.
4. Los usuarios pueden ser asociados a empresas, diagnósticos u otras funcionalidades según su rol.
5. Los administradores pueden gestionar usuarios y empresas desde el panel de administración.

## Integración

El módulo de usuarios se integra con otros módulos del sistema, como:
- **diagnostico**: Para asociar diagnósticos a usuarios o empresas.
- **marketplace**: Para gestionar la participación de usuarios en transacciones comerciales.

---

Para detalles técnicos, consulta los archivos fuente dentro de la carpeta `accounts/` o la documentación interna del proyecto.