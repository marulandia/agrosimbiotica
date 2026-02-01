# fixtures/carga_marketplace.py
from marketplace.models import OfertaResiduo, DemandaResiduo
from accounts.models import EmpresaProfile, Establecimiento

def run():
    # Empresas y establecimientos
    empresa1 = EmpresaProfile.objects.get(user__username="vallefrutal")  # 1 establecimiento
    empresa2 = EmpresaProfile.objects.get(user__username="packingandino")  # 2 establecimientos

    est1 = Establecimiento.objects.filter(empresa=empresa1).first()
    est2a, est2b = Establecimiento.objects.filter(empresa=empresa2)[:2]

    # Ofertas para empresa1 (1 establecimiento, 4 ofertas)
    OfertaResiduo.objects.create(
        empresa=empresa1,
        establecimiento=est1,
        tipo="Cáscara de nuez",
        cantidad=1200,
        unidad="kg",
        estado_fisico="seca",
        restricciones="Sin contaminantes",
        observaciones="Ideal para compostaje",
        disponible=True,
    )
    OfertaResiduo.objects.create(
        empresa=empresa1,
        establecimiento=est1,
        tipo="Pulpa de fruta",
        cantidad=800,
        unidad="kg",
        estado_fisico="húmeda",
        restricciones="Uso rápido",
        observaciones="Apto para alimentación animal",
        disponible=True,
    )
    OfertaResiduo.objects.create(
        empresa=empresa1,
        establecimiento=est1,
        tipo="Huesillo de durazno",
        cantidad=500,
        unidad="kg",
        estado_fisico="seca",
        restricciones="Ninguna",
        observaciones="Limpio, sin restos de pulpa",
        disponible=True,
    )
    OfertaResiduo.objects.create(
        empresa=empresa1,
        establecimiento=est1,
        tipo="Restos de poda",
        cantidad=2000,
        unidad="kg",
        estado_fisico="seca",
        restricciones="Sin agroquímicos",
        observaciones="Ramas trituradas",
        disponible=True,
    )

    # Ofertas para empresa2 (2 establecimientos, 3+3=6 ofertas)
    OfertaResiduo.objects.create(
        empresa=empresa2,
        establecimiento=est2a,
        tipo="Cartón usado",
        cantidad=300,
        unidad="kg",
        estado_fisico="seca",
        restricciones="Sin humedad",
        observaciones="Plegado y limpio",
        disponible=True,
    )
    OfertaResiduo.objects.create(
        empresa=empresa2,
        establecimiento=est2a,
        tipo="Plástico agrícola",
        cantidad=150,
        unidad="kg",
        estado_fisico="flexible",
        restricciones="Sin residuos químicos",
        observaciones="Film de invernadero",
        disponible=True,
    )
    OfertaResiduo.objects.create(
        empresa=empresa2,
        establecimiento=est2a,
        tipo="Palets de madera",
        cantidad=40,
        unidad="unidades",
        estado_fisico="sólido",
        restricciones="Solo palets enteros",
        observaciones="Usados pero en buen estado",
        disponible=True,
    )
    OfertaResiduo.objects.create(
        empresa=empresa2,
        establecimiento=est2b,
        tipo="Restos de fruta",
        cantidad=600,
        unidad="kg",
        estado_fisico="húmeda",
        restricciones="Uso inmediato",
        observaciones="Mezcla de manzana y pera",
        disponible=True,
    )
    OfertaResiduo.objects.create(
        empresa=empresa2,
        establecimiento=est2b,
        tipo="Vidrio roto",
        cantidad=200,
        unidad="kg",
        estado_fisico="sólido",
        restricciones="Solo vidrio transparente",
        observaciones="Sin etiquetas",
        disponible=True,
    )
    OfertaResiduo.objects.create(
        empresa=empresa2,
        establecimiento=est2b,
        tipo="Aceite usado",
        cantidad=100,
        unidad="litros",
        estado_fisico="líquido",
        restricciones="No mezclado",
        observaciones="Aceite vegetal",
        disponible=True,
    )

    # Demandas para empresa1 (3 demandas)
    DemandaResiduo.objects.create(
        empresa=empresa1,
        establecimiento=est1,
        tipo="Cartón usado",
        requerimientos="Limpio, sin humedad",
        cantidad_minima=100,
        unidad="kg",
        observaciones="Para reciclaje",
        activa=True,
    )
    DemandaResiduo.objects.create(
        empresa=empresa1,
        establecimiento=est1,
        tipo="Plástico agrícola",
        requerimientos="Film de invernadero",
        cantidad_minima=50,
        unidad="kg",
        observaciones="Para reutilización",
        activa=True,
    )
    DemandaResiduo.objects.create(
        empresa=empresa1,
        establecimiento=est1,
        tipo="Aceite usado",
        requerimientos="Vegetal, no mezclado",
        cantidad_minima=30,
        unidad="litros",
        observaciones="Para biodiésel",
        activa=True,
    )

    # Demandas para empresa2 (2 establecimientos, 2 demandas)
    DemandaResiduo.objects.create(
        empresa=empresa2,
        establecimiento=est2a,
        tipo="Cáscara de nuez",
        requerimientos="Seca, sin contaminantes",
        cantidad_minima=200,
        unidad="kg",
        observaciones="Para compost",
        activa=True,
    )
    DemandaResiduo.objects.create(
        empresa=empresa2,
        establecimiento=est2b,
        tipo="Restos de poda",
        requerimientos="Ramas trituradas",
        cantidad_minima=500,
        unidad="kg",
        observaciones="Para biomasa",
        activa=True,
    )

    print("✅ Ofertas y demandas de residuos cargadas correctamente.")
