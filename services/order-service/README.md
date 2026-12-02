# Order Service

The Order Service will own order-related business capabilities. Business logic and APIs are not implemented yet.

## Local development

This service runs independently on `127.0.0.1:8002`.

```bash
cd services/order-service
python3 -m venv myenv
source myenv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py check
python manage.py runserver 127.0.0.1:8002
```

## Initial structure

```text
config/                 # Django project configuration
orders/                 # Django application
├── api/
├── application/
├── domain/
├── infrastructure/
└── migrations/
manage.py
requirements.txt
```
