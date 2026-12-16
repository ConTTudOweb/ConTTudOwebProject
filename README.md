# ConTTudOwebProject

[![CI](https://github.com/ConTTudOweb/ConTTudOwebProject/actions/workflows/ci.yml/badge.svg)](https://github.com/ConTTudOweb/ConTTudOwebProject/actions/workflows/ci.yml)

## Como desenvolver?

Requisitos:

- Python 3.13
- pipenv
- Docker (para o PostgreSQL 17 local, alinhado ao Heroku)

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

O volume local é versionado como `postgres-data-17` porque upgrades de major version do PostgreSQL não abrem dados de uma versão anterior. Se precisar preservar dados locais em uma troca de major version, faça dump/restore antes de recriar o volume.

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

## Produção

O Heroku usa `.python-version` e o `Procfile` do repositório. Antes do deploy, configure no mínimo:

- `SECRET_KEY` com um valor longo e aleatório;
- `DEBUG=False` e `DEVELOPER=False`;
- `ALLOWED_HOSTS` com os domínios reais da aplicação;
- `DATABASE_URL` com o banco de produção;
- `USE_HTTPS=True` quando HTTPS estiver ativo no balanceador/proxy;
- `CORS_ALLOW_ALL_ORIGINS=False` e `CORS_ALLOWED_ORIGINS` somente com as origens do frontend;
- `CSRF_TRUSTED_ORIGINS` com os domínios HTTPS confiáveis, quando necessário.

Depois de validar HTTPS em produção, considere `SECURE_HSTS_SECONDS=31536000` e `SECURE_HSTS_INCLUDE_SUBDOMAINS=True`. Ative `SECURE_HSTS_PRELOAD=True` somente se o domínio for submetido ao preload list dos navegadores.
