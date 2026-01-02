# diagnostico/management/commands/carga_diagnosticos.py

from django.core.management.base import BaseCommand
from accounts.models import EmpresaProfile, Establecimiento
from diagnostico.models import Diagnostico, Dimension, Pregunta, Respuesta
from django.contrib.auth.models import User
from datetime import datetime, timedelta
import random

class Command(BaseCommand):
    help = "Carga 5 diagnósticos históricos para una empresa con dos establecimientos"

    def handle(self, *args, **kwargs):
        empresa = EmpresaProfile.objects.get(user__username="packingandino")
        establecimientos = list(empresa.establecimientos.all())
        if len(establecimientos) < 2:
            self.stdout.write(self.style.ERROR("La empresa debe tener al menos 2 establecimientos"))
            return

        user = User.objects.filter(is_superuser=True).first() or User.objects.first()
        dimensiones = list(Dimension.objects.all().order_by('id')[:10])
        preguntas_por_dim = {dim: list(Pregunta.objects.filter(dimension=dim).order_by('id')[:4]) for dim in dimensiones}

        fechas = [
            datetime.now() - timedelta(days=30),
            datetime.now() - timedelta(days=20),
            datetime.now() - timedelta(days=10),
            datetime.now() - timedelta(days=5),
            datetime.now()
        ]

        # Generar respuestas variadas por dimensión y diagnóstico
        # Cada diagnóstico tendrá un patrón diferente por dimensión
        patrones = [
            [[1, 1, 0, 0], [1, 0, 1, 0], [0, 1, 1, 0], [1, 1, 1, 0], [0, 0, 1, 1], [1, 0, 0, 1], [0, 1, 0, 1], [1, 0, 1, 1], [0, 0, 0, 1], [1, 1, 0, 1]],  # Diagnóstico 1
            [[1, 0, 1, 1], [0, 1, 1, 1], [1, 1, 0, 1], [0, 0, 1, 1], [1, 0, 0, 0], [0, 1, 0, 0], [1, 1, 1, 1], [0, 0, 1, 0], [1, 0, 1, 0], [0, 1, 0, 1]],  # Diagnóstico 2
            [[0, 0, 0, 1], [1, 1, 0, 0], [0, 1, 0, 0], [1, 0, 1, 1], [0, 1, 1, 1], [1, 1, 1, 1], [0, 0, 1, 0], [1, 0, 0, 1], [0, 1, 1, 0], [1, 1, 0, 0]],  # Diagnóstico 3
            [[1, 1, 1, 1], [0, 0, 1, 1], [1, 0, 0, 1], [0, 1, 1, 0], [1, 1, 1, 0], [0, 0, 0, 1], [1, 1, 0, 1], [0, 1, 0, 0], [1, 0, 1, 1], [0, 0, 1, 0]],  # Diagnóstico 4
            [[0, 1, 0, 1], [1, 0, 1, 0], [0, 0, 1, 1], [1, 1, 0, 0], [0, 1, 1, 0], [1, 0, 0, 1], [0, 1, 1, 1], [1, 1, 0, 1], [0, 0, 0, 1], [1, 0, 1, 0]],  # Diagnóstico 5
        ]

        # 3 diagnósticos para el primer establecimiento
        for i in range(3):
            diag = Diagnostico.objects.create(
                establecimiento=establecimientos[0],
                usuario=user,
                fecha_realizacion=fechas[i]
            )
            for dim_idx, dim in enumerate(dimensiones):
                preguntas = preguntas_por_dim[dim]
                respuestas_dim = patrones[i][dim_idx]
                for idx, preg in enumerate(preguntas):
                    Respuesta.objects.create(
                        diagnostico=diag,
                        pregunta=preg,
                        valor=respuestas_dim[idx]
                    )

        # 2 diagnósticos para el segundo establecimiento
        for i in range(3, 5):
            diag = Diagnostico.objects.create(
                establecimiento=establecimientos[1],
                usuario=user,
                fecha_realizacion=fechas[i]
            )
            for dim_idx, dim in enumerate(dimensiones):
                preguntas = preguntas_por_dim[dim]
                respuestas_dim = patrones[i][dim_idx]
                for idx, preg in enumerate(preguntas):
                    Respuesta.objects.create(
                        diagnostico=diag,
                        pregunta=preg,
                        valor=respuestas_dim[idx]
                    )

        self.stdout.write(self.style.SUCCESS("✅ 5 diagnósticos históricos cargados para packingandino (2 establecimientos) con resultados variados por dimensión."))
