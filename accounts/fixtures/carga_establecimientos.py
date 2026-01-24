# scripts/cargar_establecimientos_vallefrutal_manual.py

from accounts.models import EmpresaProfile, Establecimiento


def run():

    try:
        empresa1 = EmpresaProfile.objects.get(user__username="vallefrutal")
    except EmpresaProfile.DoesNotExist:
        print("❌ Empresa/usuario 'vallefrutal' no existe. Ejecuta primero el script de usuarios/empresas.")
        return
    try:
        empresa2 = EmpresaProfile.objects.get(user__username="packingandino")
    except EmpresaProfile.DoesNotExist:
        print("❌ Empresa/usuario 'packingandino' no existe. Ejecuta primero el script de usuarios/empresas.")
        return

    # Empresa 1: 3 establecimientos
    Establecimiento.objects.create(
        empresa=empresa1,
        nombre_establecimiento="Planta Central Valle Frutal",
        direccion="Ruta H-15 Km 8, Parcela 12",
        comuna="Rengo",
        region="O’Higgins",
        provincia="Cachapoal",
        tipo_establecimiento="planta_produccion",
    )
    Establecimiento.objects.create(
        empresa=empresa1,
        nombre_establecimiento="Centro de Acopio Norte",
        direccion="Camino Rural S/N",
        comuna="Rengo",
        region="O’Higgins",
        provincia="Cachapoal",
        tipo_establecimiento="bodega",
    )
    Establecimiento.objects.create(
        empresa=empresa1,
        nombre_establecimiento="Predio Agrícola El Roble",
        direccion="Fundo El Roble, Parcela 5",
        comuna="Rengo",
        region="O’Higgins",
        provincia="Cachapoal",
        tipo_establecimiento="otro",
    )

    # Empresa 2: 2 establecimientos
    Establecimiento.objects.create(
        empresa=empresa2,
        nombre_establecimiento="Packing Principal Andino",
        direccion="Camino a Comalle S/N",
        comuna="Teno",
        region="Maule",
        provincia="Curicó",
        tipo_establecimiento="packing",
    )
    Establecimiento.objects.create(
        empresa=empresa2,
        nombre_establecimiento="Bodega Frío Andino",
        direccion="Ruta 5 Sur Km 180",
        comuna="Teno",
        region="Maule",
        provincia="Curicó",
        tipo_establecimiento="bodega",
    )

    print("✅ 3 establecimientos para vallefrutal y 2 para packingandino cargados correctamente.")
