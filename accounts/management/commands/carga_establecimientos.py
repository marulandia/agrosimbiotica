from django.core.management.base import BaseCommand
import importlib.util
import os

class Command(BaseCommand):
    help = 'Carga establecimientos ficticios desde el script de fixtures.'

    def handle(self, *args, **options):
        fixture_path = os.path.join('accounts', 'fixtures', 'carga_establecimientos.py')
        spec = importlib.util.spec_from_file_location('carga_establecimientos', fixture_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.run()
        self.stdout.write(self.style.SUCCESS('Establecimientos ficticios cargados.'))
