
from django import forms
from .models import EmpresaProfile, Establecimiento


class EmpresaForm(forms.ModelForm):
    rol = forms.CharField(max_length=100, required=True)
    rol_otro = forms.CharField(max_length=100, required=False)
    macrosector = forms.CharField(max_length=100, required=True)

    class Meta:
        model = EmpresaProfile
        fields = [
            'nombre',           # nombre del representante/contacto
            'apellido',         # apellido del representante/contacto
            'empresa',          # razón social o nombre comercial
            'rol',              # nuevo campo rol
            'rol_otro',         # campo texto si rol=Otro
            'macrosector',      # sector económico
            'correo',           # email de contacto
            'region',           # ubicación territorial
            'provincia',        # ubicación territorial
            'comuna',           # ubicación territorial
            'calle_numero',     # dirección física
        ]


from django.contrib.auth.forms import UserCreationForm


class UserRegisterForm(UserCreationForm):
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
        fields = ['username', 'email', 'password1', 'password2', 'first_name', 'last_name']


class EstablecimientoForm(forms.ModelForm):
	class Meta:
		model = Establecimiento
		fields = [
			'nombre_establecimiento',
			'direccion',
			'comuna',
			'region',
			'provincia',
			'tipo_establecimiento',
		]
