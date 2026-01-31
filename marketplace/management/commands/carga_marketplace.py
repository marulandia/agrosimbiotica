from django.core.management.base import BaseCommand
import importlib.util
import os

class Command(BaseCommand):
    help = 'Carga datos ficticios del marketplace.'

    def handle(self, *args, **options):
        fixture_path = os.path.join('marketplace', 'fixtures', 'carga_marketplace.py')
        spec = importlib.util.spec_from_file_location('carga_marketplace', fixture_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.run()
        self.stdout.write(self.style.SUCCESS('Marketplace ficticio cargado.'))
