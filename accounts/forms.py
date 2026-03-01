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
        cleaned_data = super().clean()
        rol = cleaned_data.get('rol')
        rol_secundario = cleaned_data.get('rol_secundario')
        # No permitir que el secundario sea igual al principal
        if rol_secundario and rol_secundario == rol:
            self.add_error('rol_secundario', 'El rol secundario debe ser diferente al principal.')
