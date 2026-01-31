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

## 3. Flujo de uso del Marketplace

### A. Registro y autenticación
- Registra una cuenta de usuario (persona natural o jurídica)
- Inicia sesión

### B. Creación de empresa y establecimiento
- Crea el perfil de empresa y uno o más establecimientos
- Define actividades económicas y ubicación

### C. Publicación de ofertas y demandas
- Accede al módulo Marketplace desde el menú principal
- Publica una **Oferta de Residuo**: especifica tipo, cantidad, unidad, estado físico, restricciones y observaciones
- Publica una **Demanda de Residuo**: especifica tipo, cantidad mínima, unidad, requerimientos y observaciones

### D. Exploración y matching
- Explora las ofertas y demandas públicas
- Filtra por tipo, ubicación, estado, etc.
- Visualiza detalles de cada publicación
- Si existe compatibilidad, se genera una **Oportunidad** (match) entre oferta y demanda

### E. Gestión y trazabilidad
- El usuario puede editar o eliminar sus publicaciones
- Los administradores pueden gestionar todas las publicaciones y matches
- El sistema asegura trazabilidad y control de permisos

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
