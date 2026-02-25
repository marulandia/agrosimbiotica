# Caracterización Productiva

La caracterización productiva es un proceso clave para entender la estructura, actividades y capacidades de una empresa o establecimiento dentro del sector agroindustrial. Este proceso permite recopilar información relevante para el diagnóstico, la toma de decisiones y la gestión de recursos.

## Objetivos
- Identificar el rubro y rol principal de la empresa.
- Determinar los roles secundarios y actividades económicas.
- Recopilar datos sobre estructura económica y territorial.
- Evaluar capacidades productivas, tecnológicas y de gestión.

## Preguntas y Modelos

### 1. Datos Generales
- Razón social o nombre comercial
- Nombre y apellido del representante
- Correo y teléfono de contacto

### 2. Rol Productivo
- ¿Cuál es el rol principal de la empresa?
  - Extracción primaria
  - Productor
  - Packing
  - Industrial/Transformador
  - Acopio/Almacenamiento
  - Logística
  - Distribuidor
  - Comercializador
  - Usuario/Consumidor final
  - Gestor de residuos
  - Otro
  - Mixto
- Si el rol es "Mixto": ¿Cuáles son los roles secundarios? (selección múltiple)

### 3. Estructura Económica
- Macrosector (selección)
- Sectorial (selección dependiente de macrosector)
- Actividades económicas (selección múltiple)
- Códigos de actividad económica (según clasificación nacional)

### 4. Territorio
- Región
- Provincia
- Comuna
- Dirección (calle y número)

### 5. Capacidad Productiva y Recursos
- ¿Cuáles son los principales productos o servicios?
- ¿Qué volumen anual produce o comercializa?
- ¿Cuenta con certificaciones o estándares?
- ¿Qué tecnologías utiliza?
- ¿Cuántos trabajadores tiene?

### 6. Modelos de Datos

#### Modelo Empresa
```python
class EmpresaProfile(models.Model):
    empresa = models.CharField(max_length=255)
    nombre = models.CharField(max_length=255)
    apellido = models.CharField(max_length=255)
    correo = models.EmailField()
    telefono = models.CharField(max_length=20, blank=True)
    rol = models.CharField(max_length=50, choices=ROL_CHOICES)
    roles_secundarios = models.JSONField(default=list, blank=True)
    macrosector = models.CharField(max_length=100)
    sectorial = models.CharField(max_length=100, blank=True)
    actividades_economicas = models.JSONField(default=list, blank=True)
    actividad_economica_codigos = models.JSONField(default=list, blank=True)
    region = models.CharField(max_length=100)
    provincia = models.CharField(max_length=100)
    comuna = models.CharField(max_length=100)
    calle_numero = models.CharField(max_length=255)
    # Otros campos relevantes
```

#### Modelo Establecimiento
```python
class Establecimiento(models.Model):
    empresa = models.ForeignKey(EmpresaProfile, on_delete=models.CASCADE)
    nombre_establecimiento = models.CharField(max_length=255)
    tipo_establecimiento = models.CharField(max_length=50, choices=TIPO_CHOICES)
    comuna = models.CharField(max_length=100)
    provincia = models.CharField(max_length=100)
    direccion = models.CharField(max_length=255)
    # Otros campos relevantes
```

## Flujo de Preguntas
1. El usuario ingresa datos generales.
2. Selecciona rol principal y secundarios.
3. Completa estructura económica y territorial.
4. Responde sobre capacidades productivas.
5. El sistema almacena y visualiza la información en tarjetas y reportes.

---

## Descripción de cada set de preguntas (cards)

### 1. Datos Generales
**Descripción:**
Esta card recopila la información básica de la empresa o establecimiento. Permite identificar al representante y los datos de contacto, fundamentales para cualquier gestión o comunicación.

**Preguntas:**
- Razón social o nombre comercial
- Nombre del representante
- Apellido del representante
- Correo electrónico
- Teléfono

---

### 2. Rol Productivo
**Descripción:**
Esta card define el rol principal de la empresa dentro de la cadena productiva. Permite clasificar la empresa según su función y, si corresponde, agregar roles secundarios para empresas con actividades mixtas.

**Preguntas:**
- ¿Cuál es el rol principal de la empresa? (selección única)
- Si el rol es “Mixto”: ¿Cuáles son los roles secundarios? (selección múltiple)

**Opciones de rol principal:**
- Extracción primaria
- Productor
- Packing
- Industrial/Transformador
- Acopio/Almacenamiento
- Logística
- Distribuidor
- Comercializador
- Usuario/Consumidor final
- Gestor de residuos
- Otro
- Mixto

---

### 3. Estructura Económica
**Descripción:**
Esta card permite caracterizar la actividad económica de la empresa, su sector y sub-sector, y las actividades específicas que realiza. Es clave para el análisis sectorial y la clasificación nacional.

**Preguntas:**
- Macrosector (selección)
- Sectorial (selección dependiente de macrosector)
- Actividades económicas (selección múltiple)
- Códigos de actividad económica (según clasificación nacional)

---

### 4. Territorio
**Descripción:**
Esta card define la ubicación geográfica de la empresa o establecimiento. Permite mapear la distribución territorial y facilita la gestión logística y administrativa.

**Preguntas:**
- Región
- Provincia
- Comuna
- Dirección (calle y número)

---

### 5. Capacidad Productiva y Recursos
**Descripción:**
Esta card evalúa la capacidad productiva, los recursos disponibles y el nivel tecnológico de la empresa. Es útil para diagnósticos, benchmarking y planificación estratégica.

**Preguntas:**
- ¿Cuáles son los principales productos o servicios?
- ¿Qué volumen anual produce o comercializa?
- ¿Cuenta con certificaciones o estándares?
- ¿Qué tecnologías utiliza?
- ¿Cuántos trabajadores tiene?

---

Cada card puede presentarse como un bloque independiente en el sistema, permitiendo al usuario completar la información de manera guiada y modular.