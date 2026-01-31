from django.core.management.base import BaseCommand
import importlib.util
import os

class Command(BaseCommand):
    help = 'Carga usuarios persona jurídica desde el script de fixtures.'

    def handle(self, *args, **options):
        fixture_path = os.path.join('accounts', 'fixtures', 'carga_usuarios_pj.py')
        spec = importlib.util.spec_from_file_location('carga_usuarios_pj', fixture_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.run()
        self.stdout.write(self.style.SUCCESS('Usuarios persona jurídica cargados.'))
