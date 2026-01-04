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
    actividad_economica_codigo = forms.CharField(max_length=20, required=False, label="Código actividad económica")
    ROL_CHOICES = [
        ("extraccion_primaria", "Extracción primaria"),
        ("productor", "Productor"),
        ("packing", "Packing"),
        ("industrial_transformador", "Industrial o Transformador"),
        ("acopio_almacenamiento", "Acopio o almacenamiento"),
        ("logistica", "Logística"),
        ("distribuidor", "Distribuidor"),
        ("comercializador", "Comercializador"),
        ("usuario_consumidor_final", "Usuario o consumidor final"),
        ("gestor_residuos", "Gestor de residuos"),
        ("otro", "Otro"),
        ("mixto", "Mixto"),
    ]
    rol = forms.ChoiceField(choices=ROL_CHOICES, required=True, label="Rol principal")
    rol_otro = forms.CharField(max_length=100, required=False)
    macrosector = forms.CharField(widget=forms.HiddenInput(), required=True)
    sectorial = forms.CharField(widget=forms.HiddenInput(), required=False)
    actividad_economica = forms.CharField(widget=forms.HiddenInput(), required=False)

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
            'rol',              # nuevo campo rol
            'roles_secundarios', # roles secundarios
            'rol_otro',         # campo texto si rol=Otro
            'macrosector',      # sector económico
            'sectorial',        # sectorial
            'actividad_economica', # actividad económica
            'actividad_economica_codigo', # código actividad económica
            'correo',           # email de contacto (usuario)
            'region',           # ubicación territorial
            'provincia',        # ubicación territorial
            'comuna',           # ubicación territorial
            'calle_numero',     # dirección física
        ]
        actividad_economica_codigo = forms.CharField(widget=forms.HiddenInput(), required=False)
        region = forms.CharField(widget=forms.HiddenInput(), required=True)
        provincia = forms.CharField(widget=forms.HiddenInput(), required=True)
        comuna = forms.CharField(widget=forms.HiddenInput(), required=True)

ROL_CHOICES = [
    ("extraccion_primaria", "Extracción primaria"),
    ("productor", "Productor"),
    ("packing", "Packing"),
    ("industrial_transformador", "Industrial o Transformador"),
    ("acopio_almacenamiento", "Acopio o almacenamiento"),
    ("logistica", "Logística"),
    ("distribuidor", "Distribuidor"),
    ("comercializador", "Comercializador"),
    ("usuario_consumidor_final", "Usuario o consumidor final"),
    ("gestor_residuos", "Gestor de residuos"),
    ("otro", "Otro"),
    ("mixto", "Mixto"),
]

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
            'rol',
            'roles_secundarios',
            'rol_otro',
            # ...otros campos...
        ]
from django.contrib.auth.forms import UserCreationForm


class UserRegisterForm(UserCreationForm):
    telefono = forms.CharField(
        max_length=50,
        required=False,
        label="Teléfono",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    first_name = forms.CharField(
        max_length=150,
        required=True,
        label="Nombre",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        label="Apellido",
        widget=forms.TextInput(attrs={'class': 'form-control'})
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
        model = UserCreationForm.Meta.model
        fields = ['username', 'email', 'password1', 'password2', 'first_name', 'last_name', 'telefono']


class EstablecimientoForm(forms.ModelForm):
	class Meta:
		model = Establecimiento
		fields = [
			'nombre_establecimiento',
			'tipo_establecimiento',
			'region',
			'provincia',
			'comuna',
			'direccion',
		]
		widgets = {
			'nombre_establecimiento': forms.TextInput(attrs={'class': 'form-control'}),
			'tipo_establecimiento': forms.Select(attrs={'class': 'form-control'}),
			'region': forms.Select(attrs={'class': 'form-control'}),
			'provincia': forms.Select(attrs={'class': 'form-control'}),
			'comuna': forms.Select(attrs={'class': 'form-control'}),
			'direccion': forms.TextInput(attrs={'class': 'form-control'}),
		}
