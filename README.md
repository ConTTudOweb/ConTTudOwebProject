# ConTTudOwebProject

[![CI](https://github.com/ConTTudOweb/ConTTudOwebProject/actions/workflows/ci.yml/badge.svg)](https://github.com/ConTTudOweb/ConTTudOwebProject/actions/workflows/ci.yml)

## Como desenvolver?

Requisitos:

- Python 3.13
- pipenv
- Docker (para o PostgreSQL local)

```console
git clone https://github.com/ConTTudOweb/ConTTudOwebProject.git
cd ConTTudOwebProject
cp contrib/env-sample .env
docker compose up -d postgres
pipenv --python 3.13
pipenv sync --dev
pipenv run python manage.py migrate_schemas --shared
pipenv run coverage run --source=conttudoweb manage.py test
pipenv run coverage report
```

Comandos úteis:

```console
# verificações do Django
pipenv run python manage.py check
pipenv run python manage.py makemigrations --check --dry-run

# lint de correção/correção de imports e erros do Pyflakes
pipenv run ruff check conttudoweb manage.py

# auditoria de vulnerabilidades das dependências
pipenv requirements --dev > /tmp/requirements-dev.txt
pipenv run pip-audit --no-deps --disable-pip -r /tmp/requirements-dev.txt

# shell em um tenant específico
pipenv run python manage.py tenant_command shell --schema=demo
```

Criar um tenant local (a criação também aplica as migrações do tenant e cria o superusuário definido em `SUPERUSER_EMAIL`/`SUPERUSER_PASSWORD`):

```console
pipenv run python manage.py shell
from conttudoweb.tenants.models import Client, Domain
tenant = Client.objects.create(name="sandrofolk", schema_name="sandrofolk", domain_url="sandrofolk.conttudoweb.local")
Domain.objects.create(domain=tenant.domain_url, tenant=tenant)
```
