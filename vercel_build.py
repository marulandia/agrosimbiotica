import os
import subprocess


print("Installing psycopg and psycopg2-binary...")
subprocess.run(["pip", "install", "psycopg", "psycopg2-binary"])

print("Installing dependencies...")
subprocess.run(["pip", "install", "-r", "requirements.txt"])

print("Collecting static files...")
subprocess.run(["python", "manage.py", "collectstatic", "--noinput", "--clear"])

print("Build completed!")
