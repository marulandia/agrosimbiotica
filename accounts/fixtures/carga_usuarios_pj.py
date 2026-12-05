from django.contrib.auth.models import User
from accounts.models import EmpresaProfile

import os
DEFAULT_PASSWORD = os.environ["SEED_DEFAULT_PASSWORD"]  # solo datos demo, definir en .env

def run():
    usuarios = [
        {
            "username": "vallefrutal",
            "email": "valle@frutal.com",
            "first_name": "Valle",
            "last_name": "Frutal",
            "telefono": "912345678",
            "empresas": [
                {
                    "empresa": "Valle Frutal SpA",
                    "empresa_contacto_nombre": "Valle",
                    "empresa_contacto_apellido": "Frutal",
                    "empresa_contacto_email": "contacto@vallefrutal.com",
                    "empresa_contacto_telefono": "912345678",
                    "rol": "productor",
                    "macrosector": "agricultura",
                    "sectorial": "Fruticultura",
                    "actividad_economica": "Cultivo de uva",
                    "actividad_economica_codigo": "0113",
                    "correo": "contacto@vallefrutal.com",
                    "region": "Región de O'Higgins",
                    "provincia": "Cachapoal",
                    "comuna": "Rancagua",
                    "calle_numero": "Calle 123"
                }
            ]
        },
        {
            "username": "mariagonzalez",
            "email": "maria.gonzalez@email.com",
            "first_name": "María",
            "last_name": "González",
            "telefono": "912345679",
            "empresas": [
                {
                    "empresa": "AgroGonzález Ltda",
                    "empresa_contacto_nombre": "María",
                    "empresa_contacto_apellido": "González",
                    "empresa_contacto_email": "contacto@agrogonzalez.com",
                    "empresa_contacto_telefono": "912345679",
                    "rol": "comercializador",
                    "macrosector": "industria_manufacturera",
                    "sectorial": "Comercialización",
                    "actividad_economica": "Venta de frutas",
                    "actividad_economica_codigo": "4631",
                    "correo": "contacto@agrogonzalez.com",
                    "region": "Región Metropolitana",
                    "provincia": "Santiago",
                    "comuna": "Santiago",
                    "calle_numero": "Avenida Central 456"
                }
            ]
        },
        {
            "username": "carlossoto",
            "email": "carlos.soto@email.com",
            "first_name": "Carlos",
            "last_name": "Soto",
            "telefono": "912345680",
            "empresas": [
                {
                    "empresa": "Soto Export",
                    "empresa_contacto_nombre": "Carlos",
                    "empresa_contacto_apellido": "Soto",
                    "empresa_contacto_email": "contacto@sotoexport.com",
                    "empresa_contacto_telefono": "912345680",
                    "rol": "exportador",
                    "macrosector": "comercio",
                    "sectorial": "Exportación",
                    "actividad_economica": "Exportación de frutas",
                    "actividad_economica_codigo": "4690",
                    "correo": "contacto@sotoexport.com",
                    "region": "Región de Valparaíso",
                    "provincia": "Valparaíso",
                    "comuna": "Valparaíso",
                    "calle_numero": "Puerto 789"
                },
                {
                    "empresa": "Soto Agro",
                    "empresa_contacto_nombre": "Carlos",
                    "empresa_contacto_apellido": "Soto",
                    "empresa_contacto_email": "agro@soto.com",
                    "empresa_contacto_telefono": "912345680",
                    "rol": "productor",
                    "macrosector": "agricultura",
                    "sectorial": "Hortalizas",
                    "actividad_economica": "Cultivo de hortalizas",
                    "actividad_economica_codigo": "0114",
                    "correo": "agro@soto.com",
                    "region": "Región de Valparaíso",
                    "provincia": "Quillota",
                    "comuna": "Quillota",
                    "calle_numero": "Campo 101"
                }
            ]
        }
    ]

    for u in usuarios:
        user, created = User.objects.get_or_create(
            username=u["username"],
            defaults={
                "email": u["email"],
                "first_name": u["first_name"],
                "last_name": u["last_name"],
            },
        )
        if created:
            user.set_password(DEFAULT_PASSWORD)
            user.save()
        for empresa in u["empresas"]:
            EmpresaProfile.objects.create(
                user=user,
                nombre=u["first_name"],
                apellido=u["last_name"],
                telefono=u["telefono"],
                empresa=empresa.get("empresa", ""),
                empresa_contacto_nombre=empresa.get("empresa_contacto_nombre", ""),
                empresa_contacto_apellido=empresa.get("empresa_contacto_apellido", ""),
                empresa_contacto_email=empresa.get("empresa_contacto_email", ""),
                empresa_contacto_telefono=empresa.get("empresa_contacto_telefono", ""),
                rol=empresa.get("rol", ""),
                macrosector=empresa.get("macrosector", ""),
                sectorial=empresa.get("sectorial", ""),
                actividades_economicas=[empresa.get("actividad_economica", "")],
                actividad_economica_codigos=[empresa.get("actividad_economica_codigo", "")],
                roles_secundarios=empresa.get("roles_secundarios", []),
                rol_otro=empresa.get("rol_otro", ""),
                correo=empresa.get("correo", ""),
                region=empresa.get("region", ""),
                provincia=empresa.get("provincia", ""),
                comuna=empresa.get("comuna", ""),
                calle_numero=empresa.get("calle_numero", ""),
            )
    print(f"✅ {len(usuarios)} usuarios PJ y empresas cargados. Password: {DEFAULT_PASSWORD}")
