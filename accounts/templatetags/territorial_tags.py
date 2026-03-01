import json
from django import template
from django.conf import settings
import os

register = template.Library()

# Cargar el JSON de estructura territorial una sola vez (cache simple)
TERRITORIAL_PATH = os.path.join(settings.BASE_DIR, 'accounts', 'static', 'data', 'estructura_territorial.json')
with open(TERRITORIAL_PATH, encoding='utf-8') as f:
    TERRITORIAL = json.load(f)

# Diccionarios para acceso rápido
REGIONES = {r['codigo']: r for r in TERRITORIAL['regiones']}
PROVINCIAS = {p['codigo']: p for r in TERRITORIAL['regiones'] for p in r['provincias']}
COMUNAS = {c['codigo']: c for r in TERRITORIAL['regiones'] for p in r['provincias'] for c in p['comunas']}

@register.filter

def nombre_region(codigo):
    # Acepta int, str, sin ceros a la izquierda
    if codigo is None:
        return ''
    codigo_str = str(codigo).zfill(2)
    return REGIONES.get(codigo_str, {}).get('nombre', codigo)

@register.filter

def nombre_provincia(codigo):
    if codigo is None:
        return ''
    codigo_str = str(codigo).zfill(3)
    return PROVINCIAS.get(codigo_str, {}).get('nombre', codigo)

@register.filter

def nombre_comuna(codigo):
    if codigo is None:
        return ''
    codigo_str = str(codigo).zfill(5)
    return COMUNAS.get(codigo_str, {}).get('nombre', codigo)
