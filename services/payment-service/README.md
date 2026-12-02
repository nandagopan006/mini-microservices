# Payment Service

The Payment Service will own payment-related business capabilities. Business logic and APIs are not implemented yet.

## Local development

This service runs independently on `127.0.0.1:8004`.

```bash
cd services/payment-service
python3 -m venv myenv
source myenv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python manage.py check
python manage.py check --database default
python manage.py runserver 127.0.0.1:8004
```

Configure `.env` with the local PostgreSQL credentials for `payment_db` and `payment_user`. Never commit `.env`.

## Initial structure

```text
config/                   # Django project configuration
payments/                 # Django application
├── api/
├── application/
├── domain/
├── infrastructure/
└── migrations/
manage.py
requirements.txt
```
