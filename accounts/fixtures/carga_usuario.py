# scripts/cargar_empresas_ficticias.py

from django.contrib.auth.models import User
from accounts.models import EmpresaProfile

DEFAULT_PASSWORD = "REMOVIDO"

def create_empresa(
    username: str,
    email: str,
    first_name: str,
    last_name: str,
    *,
    nombre: str,
    apellido: str,
    empresa: str,
        rol: str,
    macrosector: str,
    correo: str,
    region: str,
    provincia: str,
    comuna: str,
    calle_numero: str,
):
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
        },
    )
    if created:
        user.set_password(DEFAULT_PASSWORD)
        user.save()

    EmpresaProfile.objects.get_or_create(
        user=user,
        defaults={
            "nombre": nombre,
            "apellido": apellido,
            "empresa": empresa,
                "rol": rol,
            "macrosector": macrosector,
            "correo": correo,
            "region": region,
            "provincia": provincia,
            "comuna": comuna,
            "calle_numero": calle_numero,
        },
    )

def run():
    empresas = [
        {
            "username": "vallefrutal",
            "email": "contacto@vallefrutal.cl",
            "first_name": "Valentina",
            "last_name": "Rojas",
            "nombre": "Valentina",
            "apellido": "Rojas",
            "empresa": "Agrícola Valle Frutal SpA",
                "rol": "productor",
            "macrosector": "agroindustria",
            "correo": "contacto@vallefrutal.cl",
            "region": "O’Higgins",
            "provincia": "Cachapoal",
            "comuna": "Rengo",
            "calle_numero": "Ruta H-15 Km 8, Parcela 12",
        },
        {
            "username": "packingandino",
            "email": "operaciones@packingandino.cl",
            "first_name": "Cristóbal",
            "last_name": "Muñoz",
            "nombre": "Cristóbal",
            "apellido": "Muñoz",
            "empresa": "Packing Andino Ltda.",
                "rol": "packing",
            "macrosector": "agroindustria",
            "correo": "operaciones@packingandino.cl",
            "region": "Maule",
            "provincia": "Curicó",
            "comuna": "Teno",
            "calle_numero": "Camino a Comalle S/N",
        },
        {
            "username": "exportsur",
            "email": "info@exportsur.cl",
            "first_name": "Camila",
            "last_name": "Soto",
            "nombre": "Camila",
            "apellido": "Soto",
            "empresa": "Exportadora SurAndes SpA",
                "rol": "exportadora",
            "macrosector": "agroindustria",
            "correo": "info@exportsur.cl",
            "region": "Ñuble",
            "provincia": "Diguillín",
            "comuna": "Chillán",
            "calle_numero": "Av. Vicente Méndez 1234, Of. 502",
        },
        {
            "username": "logisticacentral",
            "email": "contacto@logisticacentral.cl",
            "first_name": "Javier",
            "last_name": "Pérez",
            "nombre": "Javier",
            "apellido": "Pérez",
            "empresa": "Logística Central SpA",
                "rol": "distribuidor",
            "macrosector": "otros",
            "correo": "contacto@logisticacentral.cl",
            "region": "Metropolitana",
            "provincia": "Santiago",
            "comuna": "Quilicura",
            "calle_numero": "Av. Américo Vespucio 2450, Bodega 7",
        },
        {
            "username": "vinocircular",
            "email": "sustentabilidad@vinocircular.cl",
            "first_name": "Daniela",
            "last_name": "Contreras",
            "nombre": "Daniela",
            "apellido": "Contreras",
            "empresa": "VinoCircular SpA",
                "rol": "industrial",
            "macrosector": "vinos",
            "correo": "sustentabilidad@vinocircular.cl",
            "region": "O’Higgins",
            "provincia": "Colchagua",
            "comuna": "Santa Cruz",
            "calle_numero": "Camino a Apalta Km 3",
        },
        {
            "username": "semillasmaule",
            "email": "contacto@semillasmaule.cl",
            "first_name": "Tomás",
            "last_name": "Garrido",
            "nombre": "Tomás",
            "apellido": "Garrido",
            "empresa": "Semillas Maule Ltda.",
                "rol": "industrial",
            "macrosector": "semillas",
            "correo": "contacto@semillasmaule.cl",
            "region": "Maule",
            "provincia": "Talca",
            "comuna": "San Clemente",
            "calle_numero": "Ruta K-55 Km 11",
        },
        {
            "username": "bioharinamar",
            "email": "planta@bioharinamar.cl",
            "first_name": "Paula",
            "last_name": "Navarro",
            "nombre": "Paula",
            "apellido": "Navarro",
            "empresa": "BioHarinaMar SpA",
                "rol": "industrial",
            "macrosector": "mar",
            "correo": "planta@bioharinamar.cl",
            "region": "Los Lagos",
            "provincia": "Llanquihue",
            "comuna": "Puerto Montt",
            "calle_numero": "Parque Industrial, Sitio 18",
        },
        {
            "username": "agropecuariaaustral",
            "email": "admin@agropecuariaaustral.cl",
            "first_name": "Ignacio",
            "last_name": "Vega",
            "nombre": "Ignacio",
            "apellido": "Vega",
            "empresa": "Agropecuaria Austral SpA",
                "rol": "productor",
            "macrosector": "pecuario",
            "correo": "admin@agropecuariaaustral.cl",
            "region": "La Araucanía",
            "provincia": "Cautín",
            "comuna": "Temuco",
            "calle_numero": "Ruta S-70 Km 6, Fundo El Roble",
        },
        {
            "username": "gestorcero",
            "email": "operaciones@gestorcero.cl",
            "first_name": "Marcela",
            "last_name": "Ahumada",
            "nombre": "Marcela",
            "apellido": "Ahumada",
            "empresa": "GestorCero SpA",
                "rol": "gestor",
            "macrosector": "otros",
            "correo": "operaciones@gestorcero.cl",
            "region": "Biobío",
            "provincia": "Concepción",
            "comuna": "Talcahuano",
            "calle_numero": "Av. Colón 8800, Oficina 12",
        },
        {
            "username": "procesosnuble",
            "email": "contacto@procesosnuble.cl",
            "first_name": "Felipe",
            "last_name": "Araya",
            "nombre": "Felipe",
            "apellido": "Araya",
            "empresa": "Procesos Ñuble Ltda.",
                "rol": "industrial",
            "macrosector": "agroindustria",
            "correo": "contacto@procesosnuble.cl",
            "region": "Ñuble",
            "provincia": "Punilla",
            "comuna": "San Carlos",
            "calle_numero": "Camino San Carlos - Ñiquén Km 2",
        },
    ]
    for emp in empresas:
        create_empresa(**emp)

    # Cargar 2 usuarios persona natural
    personas_naturales = [
        {
            "username": "anaruiz",
            "email": "ana.ruiz@email.com",
            "first_name": "Ana",
            "last_name": "Ruiz",
        },
        {
            "username": "pedroalvarez",
            "email": "pedro.alvarez@email.com",
            "first_name": "Pedro",
            "last_name": "Álvarez",
        },
    ]
    for p in personas_naturales:
        user, created = User.objects.get_or_create(
            username=p["username"],
            defaults={
                "email": p["email"],
                "first_name": p["first_name"],
                "last_name": p["last_name"],
            },
        )
        if created:
            user.set_password(DEFAULT_PASSWORD)
            user.save()
    print(f"✅ {len(empresas)} empresas ficticias y {len(personas_naturales)} personas naturales cargadas/aseguradas. Password: {DEFAULT_PASSWORD}")