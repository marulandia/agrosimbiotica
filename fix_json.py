#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Script para corregir el archivo estructura_economica.json"""

import json
import re

def fix_json_file(input_file, output_file=None):
    """
    Corrige saltos de línea en strings JSON y otros problemas de formato
    """
    if output_file is None:
        output_file = input_file
    
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Identificar y corregir saltos de línea dentro de strings
    # Patrón: "text
    # text"
    # Lo reemplazamos por "text text"
    content = re.sub(r'"\s*\n\s*([^"\n]+)"\s*\n', r' \1" ', content)
    
    # Cargar y reformatear el JSON
    try:
        data = json.loads(content)
        
        # Guardar con formato correcto
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Archivo corregido y guardado en: {output_file}")
        return True
        
    except json.JSONDecodeError as e:
        print(f"❌ Error parseando JSON: {e}")
        print(f"   Línea: {e.lineno}, Columna: {e.colno}")
        print(f"   Mensaje: {e.msg}")
        
        # Mostrar contexto del error
        lines = content.split('\n')
        if e.lineno > 0:
            start = max(0, e.lineno - 3)
            end = min(len(lines), e.lineno + 2)
            print("\nContexto del error:")
            for i in range(start, end):
                marker = ">>> " if i == e.lineno - 1 else "    "
                print(f"{marker}{i+1:4d}: {lines[i]}")
        
        return False

if __name__ == "__main__":
    input_file = "accounts/static/data/estructura_economica.json"
    fix_json_file(input_file)
