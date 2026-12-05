import subprocess
import sys
import os

CONTAINER_NAME = "postgres-agrosimbiotica"
POSTGRES_USER = os.environ.get("POSTGRES_USER", "agro")
POSTGRES_PASSWORD = os.environ["POSTGRES_PASSWORD"]
POSTGRES_DB = "agrodb"
POSTGRES_IMAGE = "postgres:15"
PORT = "5432"

# Check if container already exists
ps = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}"], capture_output=True, text=True)
if CONTAINER_NAME in ps.stdout.split():
    print(f"El contenedor '{CONTAINER_NAME}' ya existe. Intentando iniciar...")
    subprocess.run(["docker", "start", CONTAINER_NAME], check=True)
else:
    print(f"Creando y ejecutando el contenedor '{CONTAINER_NAME}'...")
    subprocess.run([
        "docker", "run", "--name", CONTAINER_NAME,
        "-e", f"POSTGRES_USER={POSTGRES_USER}",
        "-e", f"POSTGRES_PASSWORD={POSTGRES_PASSWORD}",
        "-e", f"POSTGRES_DB={POSTGRES_DB}",
        "-p", f"{PORT}:5432",
        "-d", POSTGRES_IMAGE
    ], check=True)

print(f"PostgreSQL corriendo en localhost:{PORT} (usuario: {POSTGRES_USER}, db: {POSTGRES_DB})")
