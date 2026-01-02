# scripts/cargar_establecimientos_vallefrutal_manual.py

from accounts.models import EmpresaProfile, Establecimiento


def run():
    empresa1 = EmpresaProfile.objects.get(user__username="vallefrutal")
    empresa2 = EmpresaProfile.objects.get(user__username="packingandino")

    # Empresa 1: 3 establecimientos
    Establecimiento.objects.create(
        empresa=empresa1,
        nombre_establecimiento="Planta Central Valle Frutal",
        direccion="Ruta H-15 Km 8, Parcela 12",
        comuna="Rengo",
        region="O’Higgins",
        provincia="Cachapoal",
        tipo_establecimiento="Planta de proceso",
    )
    Establecimiento.objects.create(
        empresa=empresa1,
        nombre_establecimiento="Centro de Acopio Norte",
        direccion="Camino Rural S/N",
        comuna="Rengo",
        region="O’Higgins",
        provincia="Cachapoal",
        tipo_establecimiento="Centro de acopio",
    )
    Establecimiento.objects.create(
        empresa=empresa1,
        nombre_establecimiento="Predio Agrícola El Roble",
        direccion="Fundo El Roble, Parcela 5",
        comuna="Rengo",
        region="O’Higgins",
        provincia="Cachapoal",
        tipo_establecimiento="Predio agrícola",
    )

    # Empresa 2: 2 establecimientos
    Establecimiento.objects.create(
        empresa=empresa2,
        nombre_establecimiento="Packing Principal Andino",
        direccion="Camino a Comalle S/N",
        comuna="Teno",
        region="Maule",
        provincia="Curicó",
        tipo_establecimiento="Packing",
    )
    Establecimiento.objects.create(
        empresa=empresa2,
        nombre_establecimiento="Bodega Frío Andino",
        direccion="Ruta 5 Sur Km 180",
        comuna="Teno",
        region="Maule",
        provincia="Curicó",
        tipo_establecimiento="Bodega de frío",
    )

    print("✅ 3 establecimientos para vallefrutal y 2 para packingandino cargados correctamente.")
