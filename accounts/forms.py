# --- ModelForms para Campaña Anual Agrícola ---
from django import forms
from .models import CampaniaAgricola, CampaniaEspecie, CampaniaEspecieTemporalidad, CampaniaLabor, CampaniaResiduo

class CampaniaAgricolaForm(forms.ModelForm):
    class Meta:
        model = CampaniaAgricola
        fields = ['anio', 'nombre', 'establecimiento', 'actividad_codigo', 'observaciones']
        widgets = {
            'anio': forms.NumberInput(attrs={'min': 2000, 'max': 2100}),
            'observaciones': forms.Textarea(attrs={'rows': 2}),
        }

class CampaniaEspecieForm(forms.ModelForm):
    class Meta:
        model = CampaniaEspecie
        fields = ['especie_codigo', 'especie_nombre', 'superficie_ha', 'produccion', 'unidad_produccion', 'destino', 'observacion']
        widgets = {
            'superficie_ha': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01'}),
            'produccion': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'observacion': forms.Textarea(attrs={'rows': 2}),
        }

class CampaniaEspecieTemporalidadForm(forms.ModelForm):
    class Meta:
        model = CampaniaEspecieTemporalidad
        fields = ['mes_inicio_siembra', 'mes_inicio_cosecha', 'mes_fin_cosecha', 'meses_intensidad', 'cosecha_escalonada']

class CampaniaLaborForm(forms.ModelForm):
    class Meta:
        model = CampaniaLabor
        fields = ['labor_codigo', 'labor_nombre', 'meses_ejecucion', 'intensidad', 'observacion']
        widgets = {
            'observacion': forms.TextInput(),
        }

class CampaniaResiduoForm(forms.ModelForm):
    class Meta:
        model = CampaniaResiduo
        fields = ['labor_codigo', 'residuo_codigo', 'residuo_nombre', 'generado', 'cantidad', 'unidad', 'periodicidad', 'metodo_estimacion', 'ler_codigo', 'ler_descripcion']
        widgets = {
            'cantidad': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'ler_descripcion': forms.TextInput(attrs={'readonly': True}),
        }
# Formulario para datos anuales de producción
from .models import ProduccionAnualEstablecimiento

class ProduccionAnualEstablecimientoForm(forms.ModelForm):
    class Meta:
        model = ProduccionAnualEstablecimiento
        fields = ['anio', 'volumen_total', 'observaciones']
from .models import (
    PerfilAgricola, PerfilGanadero, PerfilServiciosAgricolas, PerfilForestal, PerfilPesca, PerfilAcuicultura
)

# Formularios para perfiles estructurales Macrosector A
class PerfilAgricolaForm(forms.ModelForm):
    CERTIFICACIONES_CHOICES = [
        ("Orgánica", "Orgánica"),
        ("Global GAP", "Global GAP"),
        ("Comercio justo", "Comercio justo"),
        ("Otra", "Otra"),
    ]

    certificaciones = forms.MultipleChoiceField(
        choices=CERTIFICACIONES_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="¿Cuenta con certificaciones?"
    )
    certificacion_otro = forms.CharField(
        required=False,
        label="Otra certificación"
    )

    tipo_unidad_productiva = forms.ChoiceField(
        choices=[
            ("Predio", "Predio"),
            ("Parcela", "Parcela"),
            ("Invernadero", "Invernadero"),
            ("Centro de propagación", "Centro de propagación"),
            ("Otro", "Otro")
        ],
        widget=forms.Select,
        label="Tipo de unidad productiva"
    )

    sistema_productivo = forms.ChoiceField(
        choices=[
            ("Convencional", "Convencional"),
            ("Orgánico certificado", "Orgánico certificado"),
            ("Agroecológico", "Agroecológico"),
            ("Mixto", "Mixto")
        ],
        widget=forms.Select,
        label="Sistema productivo predominante"
    )

    frecuencia_retiro = forms.ChoiceField(
        choices=[
            ("", "---------"),
            ("Semanal", "Semanal"),
            ("Quincenal", "Quincenal"),
            ("Mensual", "Mensual"),
            ("Eventual", "Eventual")
        ],
        required=False,
        widget=forms.Select,
        label="Frecuencia de retiro"
    )

    class Meta:
        model = PerfilAgricola
        exclude = ["establecimiento"]
        widgets = {
            'superficie_total': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01'}),
            'superficie_bajo_riego': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'superficie_productiva': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'trabajadores_permanentes': forms.NumberInput(attrs={'min': '0'}),
            'trabajadores_temporales': forms.NumberInput(attrs={'min': '0'}),
            'distancia_centro_acopio': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'distancia_mercado': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
        }

    def clean(self):
        cleaned = super().clean()
        superficie_total = cleaned.get('superficie_total')
        superficie_bajo_riego = cleaned.get('superficie_bajo_riego')
        superficie_productiva = cleaned.get('superficie_productiva')
        trabajadores_permanentes = cleaned.get('trabajadores_permanentes')
        trabajadores_temporales = cleaned.get('trabajadores_temporales')
        tiene_gestor_autorizado = cleaned.get('tiene_gestor_autorizado')
        frecuencia_retiro = cleaned.get('frecuencia_retiro')
        certificaciones = cleaned.get('certificaciones')
        certificacion_otro = cleaned.get('certificacion_otro')

        if superficie_total is not None and superficie_total <= 0:
            self.add_error('superficie_total', 'La superficie total debe ser mayor a 0.')
        if superficie_bajo_riego is not None and superficie_total is not None:
            if superficie_bajo_riego > superficie_total:
                self.add_error('superficie_bajo_riego', 'No puede ser mayor que la superficie total.')
        if superficie_productiva is not None and superficie_total is not None:
            if superficie_productiva > superficie_total:
                self.add_error('superficie_productiva', 'No puede ser mayor que la superficie total.')
        if trabajadores_permanentes is not None and trabajadores_permanentes < 0:
            self.add_error('trabajadores_permanentes', 'Debe ser 0 o mayor.')
        if trabajadores_temporales is not None and trabajadores_temporales < 0:
            self.add_error('trabajadores_temporales', 'Debe ser 0 o mayor.')
        if not tiene_gestor_autorizado:
            cleaned['frecuencia_retiro'] = ''
            cleaned['nombre_gestor'] = ''
        else:
            if not frecuencia_retiro:
                self.add_error('frecuencia_retiro', 'Debe indicar la frecuencia de retiro.')
            if not cleaned.get('nombre_gestor'):
                self.add_error('nombre_gestor', 'Debe indicar el nombre del gestor.')
        if certificaciones and 'Otra' in certificaciones:
            if not certificacion_otro:
                self.add_error('certificacion_otro', 'Debe especificar la otra certificación.')
        return cleaned

    def save(self, commit=True):
        instance = super().save(commit=False)
        # Guardar certificaciones como lista en JSONField
        instance.certificaciones = self.cleaned_data.get('certificaciones', [])
        if commit:
            instance.save()
        return instance

class PerfilGanaderoForm(forms.ModelForm):
    class Meta:
        model = PerfilGanadero
        fields = ['tipo_ganado', 'cantidad_animales', 'sistema_produccion', 'infraestructura']

class PerfilServiciosAgricolasForm(forms.ModelForm):
    class Meta:
        model = PerfilServiciosAgricolas
        fields = ['tipo_servicio', 'maquinaria', 'personal']

class PerfilForestalForm(forms.ModelForm):
    class Meta:
        model = PerfilForestal
        fields = ['superficie_forestal_ha', 'especies_forestales', 'manejo_forestal']

class PerfilPescaForm(forms.ModelForm):
    class Meta:
        model = PerfilPesca
        fields = ['tipo_pesca', 'embarcaciones', 'volumen_desembarque']

class PerfilAcuiculturaForm(forms.ModelForm):
    class Meta:
        model = PerfilAcuicultura
        fields = ['especie_cultivada', 'volumen_produccion', 'sistema_cultivo']
SECTOR_PRODUCTIVO_CHOICES = [
    ("agricola", "Agrícola"),
    ("manufactura", "Manufactura"),
    ("minas_canterias", "Minas y Canterías"),
    ("energia_agua", "Energía y Agua"),
    ("construccion", "Construcción"),
    ("comercio", "Comercio"),
    ("turismo", "Turismo"),
    ("gastronomia", "Gastronomía"),
    ("transporte_comunicaciones", "Transporte y comunicaciones"),
    ("servicios_1", "Servicios 1"),
    ("servicios_2", "Servicios 2"),
]

# Choices de roles finales definidos una sola vez
ROL_CHOICES = [
    ("extraccion_primaria", "Extracción primaria"),
    ("productor", "Productor"),
    ("packing", "Packing"),
    ("industrial_transformador", "Industrial o transformador"),
    ("transformador_subproductos", "Transformador de subproductos"),
    ("acopio_almacenamiento", "Acopio o almacenamiento"),
    ("logistica", "Logística"),
    ("distribuidor", "Distribuidor"),
    ("comercializador", "Comercializador"),
    ("usuario_consumidor_final", "Usuario o consumidor final"),
    ("valorizador", "Valorizador"),
    ("gestor_residuos", "Gestor de residuos"),
    ("facilitador_tecnico", "Facilitador técnico / I+D / certificación"),
]

from django import forms
from .models import EmpresaProfile, Establecimiento


MACROSECTOR_CHOICES = [
    ("agricultura", "Agricultura, servicios agrícolas, caza, pesca y silvicultura"),
    ("minas", "Minas, canteras y petróleo"),
    ("industria_manufacturera", "Industria manufacturera"),
]

class EmpresaForm(forms.ModelForm):
    telefono = forms.CharField(max_length=50, required=False, label="Teléfono de contacto (usuario)")
    empresa_contacto_nombre = forms.CharField(max_length=150, required=False, label="Nombre de contacto empresa")
    empresa_contacto_apellido = forms.CharField(max_length=150, required=False, label="Apellido de contacto empresa")
    empresa_contacto_email = forms.EmailField(required=False, label="Email de contacto empresa")
    empresa_contacto_telefono = forms.CharField(max_length=50, required=False, label="Teléfono de contacto empresa")
    # Eliminados: macrosector, sectorial, actividades_economicas, actividad_economica_codigos

    class Meta:
        model = EmpresaProfile
        fields = [
            'telefono',
            'nombre',           # nombre del representante/contacto (usuario)
            'apellido',         # apellido del representante/contacto (usuario)
            'empresa',          # razón social o nombre comercial
            'empresa_contacto_nombre',
            'empresa_contacto_apellido',
            'empresa_contacto_email',
            'empresa_contacto_telefono',
            'correo',           # email de contacto (usuario)
            'region',           # ubicación territorial
            'provincia',        # ubicación territorial
            'comuna',           # ubicación territorial
            'calle_numero',     # dirección física
        ]
        region = forms.CharField(widget=forms.HiddenInput(), required=True)
        provincia = forms.CharField(widget=forms.HiddenInput(), required=True)
        comuna = forms.CharField(widget=forms.HiddenInput(), required=True)


class EmpresaProfileForm(forms.ModelForm):
    rol = forms.ChoiceField(choices=ROL_CHOICES, required=True, label="Rol principal")
    roles_secundarios = forms.MultipleChoiceField(
        choices=ROL_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Roles secundarios (si aplica)"
    )
    rol_otro = forms.CharField(max_length=100, required=False, label="Especificar si rol=Otro")

    class Meta:
        model = EmpresaProfile
        fields = [
            'telefono',
            'nombre',           # nombre del representante/contacto (usuario)
            'apellido',         # apellido del representante/contacto (usuario)
            'empresa',          # razón social o nombre comercial
            'empresa_contacto_nombre',
            'empresa_contacto_apellido',
            'empresa_contacto_email',
            'empresa_contacto_telefono',
            'macrosector',      # sector económico
            'sectorial',        # sectorial
            'actividades_economicas', # actividades económicas (múltiples)
            'actividad_economica_codigos', # códigos actividades económicas
            'correo',           # email de contacto (usuario)
            'region',           # ubicación territorial
            'provincia',        # ubicación territorial
            'comuna',           # ubicación territorial
            'calle_numero',     # dirección física
        ]

from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    username = forms.CharField(
        max_length=150,
        required=True,
        label="Usuario",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    password1 = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    password2 = forms.CharField(
        label="Confirmar contraseña",
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]


class EstablecimientoForm(forms.ModelForm):
    macrosector = forms.CharField(widget=forms.HiddenInput(), required=True)
    sectorial = forms.CharField(widget=forms.HiddenInput(), required=False)
    actividades_economicas = forms.CharField(widget=forms.HiddenInput(), required=False)
    actividad_economica_codigos = forms.CharField(widget=forms.HiddenInput(), required=False)
    rol = forms.ChoiceField(choices=ROL_CHOICES, required=True, label="Rol principal del establecimiento")
    rol_secundario = forms.ChoiceField(choices=ROL_CHOICES, required=False, label="Rol secundario (si aplica)")

    class Meta:
        model = Establecimiento
        fields = [
            'nombre_establecimiento',
            'tipo_establecimiento',
            'region',
            'provincia',
            'comuna',
            'direccion',
            'rol',
            'rol_secundario',
            'macrosector',      # sector económico
            'sectorial',        # sectorial
            'actividades_economicas', # actividades económicas (múltiples)
            'actividad_economica_codigos', # códigos actividades económicas
        ]
        widgets = {
            'nombre_establecimiento': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo_establecimiento': forms.Select(attrs={'class': 'form-control'}),
            'region': forms.Select(attrs={'class': 'form-control'}),
            'provincia': forms.Select(attrs={'class': 'form-control'}),
            'comuna': forms.Select(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        import json
        cleaned_data = super().clean()
        rol = cleaned_data.get('rol')
        rol_secundario = cleaned_data.get('rol_secundario')
        # No permitir que el secundario sea igual al principal
        if rol_secundario and rol_secundario == rol:
            self.add_error('rol_secundario', 'El rol secundario debe ser diferente al principal.')

        # Parsear los campos JSON ocultos
        for field in ['actividades_economicas', 'actividad_economica_codigos']:
            val = cleaned_data.get(field)
            if val and isinstance(val, str):
                try:
                    cleaned_data[field] = json.loads(val)
                except Exception:
                    cleaned_data[field] = []
        return cleaned_data
