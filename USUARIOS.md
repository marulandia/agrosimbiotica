# Módulo de Usuarios (accounts)

Este documento describe el propósito, la estructura y el funcionamiento del módulo `accounts` dentro del proyecto.

## ¿Qué es el módulo de Usuarios?

El módulo `accounts` gestiona todo lo relacionado con los usuarios de la plataforma, incluyendo autenticación, registro, perfiles y permisos. Permite administrar tanto usuarios individuales como empresas, y define los roles y características de cada uno.

## Funcionalidades principales

- Registro y autenticación de usuarios.
- Gestión de perfiles de usuario y empresa.
- Formularios personalizados para la edición de datos personales y empresariales.
- Asignación de roles y permisos.
- Carga masiva de usuarios y empresas mediante scripts.
- Integración con otros módulos para asociar usuarios a diagnósticos, marketplace, etc.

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