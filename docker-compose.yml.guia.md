# Docker Compose para Django + PostgreSQL

Este archivo permite levantar tanto la base de datos PostgreSQL como la aplicación Django (incluyendo WSGI) en contenedores Docker, evitando problemas de configuración local.

## 1. Crea el archivo docker-compose.yml en la raíz del proyecto:

```yaml
version: '3.9'
services:
  db:
    image: postgres:14
    container_name: postgres-agrosimbiotica
    restart: always
    environment:
      POSTGRES_DB: agrodb
      POSTGRES_USER: agro
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  web:
    build: .
    container_name: django-agrosimbiotica
    command: gunicorn agrosimbiotica.wsgi:application --bind 0.0.0.0:8000
    volumes:
      - .:/code
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - db

volumes:
  postgres_data:
```

## 2. Crea el archivo Dockerfile en la raíz del proyecto:

```Dockerfile
FROM python:3.9
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
WORKDIR /code
COPY requirements.txt /code/
RUN pip install --upgrade pip && pip install -r requirements.txt
COPY . /code/
```

## 3. Configura tu archivo .env (ya lo tienes en el README):

```
SECRET_KEY=tu-secret-key-aqui
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=postgres://agro:${POSTGRES_PASSWORD}@db:5432/agrodb
```

## 4. Levanta los servicios:

```bash
docker-compose up --build
```

## 5. Accede a la aplicación:
- Django: http://localhost:8000/
- Admin: http://localhost:8000/admin/

---

Con esto, todo el entorno (Django + WSGI + PostgreSQL) corre en Docker y es replicable en cualquier máquina.
