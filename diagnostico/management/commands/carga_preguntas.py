"""
Management command para cargar las 10 dimensiones y 40 preguntas del diagnóstico de economía circular.
Ejecutar con: python manage.py carga_preguntas
"""

from django.core.management.base import BaseCommand
from diagnostico.models import Dimension, Pregunta


class Command(BaseCommand):
    help = 'Carga las dimensiones y preguntas del diagnóstico de economía circular'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Cargando dimensiones y preguntas...'))
        
        dimensiones = [
            ("Estrategia Circular", [
                "1. La empresa ha incorporado principios de economia circular en su mision, vision o plan estrategico? (Ej. Esta presente en la mision, vision o metas de la empresa?)",
                "2. Existe un responsable o equipo dedicado a implementar practicas de sostenibilidad y economia circular? (Una persona o area que lidere la implementacion de estas iniciativas.)",
                "3. La empresa utiliza indicadores para medir avances en circularidad y mejorar decisiones? (Como KPIs de reduccion de residuos o uso de recursos.)",
                "4. La estrategia de economia circular cuenta con presupuesto anual y un plan de implementacion con responsables y plazos definidos?",
            ]),
            ("Vinculacion con el entorno", [
                "5. La empresa participa en asociaciones, camaras de comercio u otras redes locales para impulsar la economia circular? (Por ejemplo, camaras de comercio, gremios o proyectos comunitarios.)",
                "6. Conocen los sectores productivos, recursos y desafios ambientales del territorio donde operan? (Saber que empresas estan cerca y que recursos o problemas tienen.)",
                "7. La empresa ha identificado oportunidades de colaboracion o aprovechamiento de residuos con otras organizaciones del entorno? (Por ejemplo, uso compartido de recursos o aprovechamiento de residuos.)",
                "8. La empresa participa en proyectos colaborativos (publico–privados o clusteres) con metas e indicadores compartidos en circularidad?",
            ]),
            ("Gestion de recursos", [
                "9. La empresa lleva un registro actualizado del consumo de materias primas, energia y agua? (Tener estos datos es clave para identificar mejoras.)",
                "10. Se prioriza el uso de materias primas recicladas, renovables o de bajo impacto ambiental? (Ej. proveedores locales, certificaciones verdes.)",
                "11. La politica de compras incluye criterios de sostenibilidad (proveedores locales, sellos verdes, certificaciones)? (Por ejemplo, elegir proveedores con practicas responsables.)",
                "12. Existen metas cuantificadas de reduccion de consumo de agua, energia y materiales, con seguimiento trimestral?",
            ]),
            ("Gestion de residuos y valorizacion", [
                "13. La empresa clasifica y cuantifica los residuos que genera (por tipo y volumen)? (Saber que tipo de residuos produce y cuanto genera.)",
                "14. Existen protocolos para reducir, reutilizar o reciclar residuos en los procesos internos? (Implementar planes para evitar que terminen en vertederos.)",
                "15. Se verifica el destino final de los residuos entregados a gestores externos (ej. compostaje, reciclaje, disposicion segura)? (Ej. si realmente son reciclados, compostados o dispuestos de forma segura.)",
                "16. La empresa ha implementado proyectos de valorizacion de subproductos/residuos con trazabilidad y resultados medidos?",
            ]),
            ("Diseno circular e innovacion", [
                "17. La empresa aplica metodologias de ecodiseno, ACV o similares? (Para evaluar y redisenar productos o servicios.)",
                "18. Los productos o servicios incluyen componentes reutilizables, modulares o faciles de reparar? (Para que duren mas y no terminen rapido como desecho.)",
                "19. Se desarrollan proyectos piloto o innovaciones para reducir impactos y mejorar la circularidad de la oferta? (Ej. redisenos de empaques, nuevos materiales, servicios en vez de productos.)",
                "20. Se realizan evaluaciones de ciclo de vida (ACV) o pruebas de reciclabilidad/biodegradabilidad en productos/packaging clave?",
            ]),
            ("Colaboracion e intercambio industrial", [
                "21. Existen acuerdos formales para compartir recursos, infraestructura o logistica con otras empresas? (Por ejemplo, bodegas, transporte o maquinaria.)",
                "22. La empresa ha identificado si los residuos de terceros pueden convertirse en insumos para sus procesos? (Transformar lo que otros desechan en materia prima propia.)",
                "23. Se promueven beneficios compartidos (reduccion de costos, acceso a nuevos mercados) mediante la colaboracion con el entorno? (Ahorro de costos, nuevos clientes, acceso a tecnologia.)",
                "24. La empresa mantiene acuerdos vigentes de simbiosis industrial (intercambio de subproductos/infraestructura) con reportes de beneficio mutuo?",
            ]),
            ("Extension del ciclo de vida y reparabilidad", [
                "25. La empresa disena productos que puedan actualizarse, reutilizarse o reciclarse facilmente? (Evitar que se vuelvan obsoletos rapidamente.)",
                "26. Se ofrecen servicios de reparacion, mantenimiento o recambio de piezas para evitar el desecho prematuro? (Para alargar la vida util de productos y reducir desechos.)",
                "27. La empresa comunica claramente la vida util de los productos y como cuidarlos para prolongarla?",
                "28. Existen programas formales de reparacion, mantenimiento, garantia extendida o recompra para extender la vida util?",
            ]),
            ("Energia renovable y eficiencia energetica", [
                "29. La empresa mide su consumo energetico de manera regular (electricidad, combustibles, etc.)? (Ej. auditorias energeticas, mediciones mensuales.)",
                "30. Se han implementado fuentes de energia renovable (solar, eolica, biomasa, etc.) en la operacion? (Incluso parcialmente.)",
                "31. Existen planes de eficiencia energetica para reducir consumo y costos? (Ej. iluminacion LED, aislamiento termico, maquinaria eficiente)",
                "32. La empresa ejecuta un plan anual de eficiencia energetica con inversiones, retorno esperado e implementacion de renovables?",
            ]),
            ("Impacto ambiental y social", [
                "33. La empresa evalua los impactos ambientales de sus insumos y procesos? (Ej. huella de carbono, consumo de agua)",
                "34. Se desarrollan programas de impacto social positivo? (Ej. empleo local, capacitacion, apoyo a la comunidad)",
                "35. Se aplican estrategias para reducir impactos y promover el uso responsable de materias primas?",
                "36. Publica la empresa un reporte anual (o ficha publica) con indicadores ambientales y sociales auditables o verificados?",
            ]),
            ("Educacion y sensibilizacion interna", [
                "37. La empresa realiza capacitaciones o talleres internos sobre sostenibilidad y consumo responsable? (Para que el equipo entienda la importancia de la economia circular.)",
                "38. Se involucra al personal en campanas para reducir desperdicios y fomentar buenas practicas? (Ej. separar residuos, ahorrar energia, proponer mejoras.)",
                "39. Existen incentivos o reconocimientos para el personal que aporta ideas de circularidad o ahorro de recursos?",
                "40. Existe un programa anual de formacion con metas de cobertura, evaluaciones y campanas internas?",
            ]),
        ]

        total_dimensiones = 0
        total_preguntas = 0

        for orden_dim, (nombre, preguntas) in enumerate(dimensiones, start=1):
            dim, created = Dimension.objects.get_or_create(
                nombre=nombre,
                defaults={'orden': orden_dim}
            )
            if created:
                total_dimensiones += 1
                self.stdout.write(self.style.SUCCESS(f'  ✓ Dimensión creada: {nombre}'))
            
            for orden_preg, texto in enumerate(preguntas, start=1):
                preg, created = Pregunta.objects.get_or_create(
                    dimension=dim,
                    texto=texto,
                    defaults={'orden': orden_preg}
                )
                if created:
                    total_preguntas += 1

        self.stdout.write(self.style.SUCCESS(f'\n✓ Proceso completado:'))
        self.stdout.write(self.style.SUCCESS(f'  - Dimensiones creadas: {total_dimensiones}'))
        self.stdout.write(self.style.SUCCESS(f'  - Preguntas creadas: {total_preguntas}'))
        self.stdout.write(self.style.SUCCESS(f'  - Total dimensiones en BD: {Dimension.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  - Total preguntas en BD: {Pregunta.objects.count()}'))

