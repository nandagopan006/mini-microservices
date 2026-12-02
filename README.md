# mini-microservices
# Mini Microservices

A practical ecommerce system built using a microservices architecture.

## Services

| Service | Local port | Status |
| --- | ---: | --- |
| Catalog Service | 8001 | Bootstrapped |
| Order Service | 8002 | Bootstrapped |
| Inventory Service | 8003 | Bootstrapped |
| Payment Service | 8004 | Bootstrapped |

## Technology Stack

- Backend: Django and Django REST Framework
- Frontend: React and Vite
- Database: PostgreSQL
- Messaging: RabbitMQ
- Containerization: Docker and Docker Compose
- API Documentation: Swagger / OpenAPI

## Architecture

Monorepo with independently structured microservices.
Each service owns its business logic and database.

Each Django service has its own `myenv` virtual environment and can be checked and started from its service directory. For example:

```bash
cd services/order-service
source myenv/bin/activate
python manage.py check
python manage.py runserver 127.0.0.1:8002
```

## Project Status

Under development.

## PostgreSQL

Each service owns an isolated PostgreSQL database and uses a dedicated login role on the local PostgreSQL 18 install (`127.0.0.1:5432`).

Quick local setup:

1. Install dependencies in that service's `myenv`: `pip install -r requirements.txt`
2. Copy `services/<service>/.env.example` to `services/<service>/.env`
3. Fill in unique `DJANGO_SECRET_KEY` and `DB_PASSWORD` values (never commit `.env`)
4. Create the matching role/database as documented in [`docs/postgresql-development.md`](docs/postgresql-development.md)
5. Verify with `python manage.py check` and `python manage.py check --database default`

Full database provisioning, privilege hardening, and verification steps live in [`docs/postgresql-development.md`](docs/postgresql-development.md).
