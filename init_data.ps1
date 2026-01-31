# Windows PowerShell script to initialize essential data for AgroSimbiótica
# Runs management commands to load questions, users, companies, and establishments

$ErrorActionPreference = 'Stop'

python manage.py carga_preguntas
try { python manage.py carga_usuarios } catch { Write-Host "carga_usuarios falló o no existe, continuando..." }
try { python manage.py carga_empresas } catch { Write-Host "carga_empresas falló o no existe, continuando..." }
try { python manage.py carga_establecimientos } catch { Write-Host "carga_establecimientos falló o no existe, continuando..." }

Write-Host "Carga de datos iniciales completada."
