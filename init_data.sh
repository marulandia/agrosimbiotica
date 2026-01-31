#!/bin/bash
# Script para inicializar datos esenciales del proyecto AgroSimbiótica
# Ejecuta la carga de preguntas, usuarios, empresas y establecimientos

set -e

python manage.py carga_preguntas
python manage.py carga_usuarios || true
python manage.py carga_empresas || true
python manage.py carga_establecimientos || true

echo "Carga de datos iniciales completada."
