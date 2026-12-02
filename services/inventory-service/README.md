# Inventory Service

The Inventory Service owns product stock quantities, available and reserved stock, and the lifecycle of stock reservations. Product details remain owned by Catalog Service, while order details remain owned by Order Service.

## Database models

- `Stock` stores one row per catalog product with available and reserved quantities. Database check constraints prevent negative quantities.
- `StockReservation` stores an order/product reservation with `RESERVED`, `COMMITTED`, or `RELEASED` status. The database enforces positive quantities and one reservation per order/product pair.

`product_id` and `order_id` are scalar identifiers rather than foreign keys because those entities belong to other services and databases. Inventory operations that change quantities must use `transaction.atomic()` with `select_for_update()` on the relevant stock row; model constraints alone do not prevent concurrent overselling.

## Local development

This service runs independently on `127.0.0.1:8003`.

```bash
cd services/inventory-service
python3 -m venv myenv
source myenv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python manage.py check
python manage.py check --database default
python manage.py runserver 127.0.0.1:8003
```

Configure `.env` with the local PostgreSQL credentials for `inventory_db` and `inventory_user`. Never commit `.env`.

Apply this service's migrations independently:

```bash
python manage.py migrate
python manage.py showmigrations inventory
```

The migration targets only `inventory_db`; it does not access Catalog, Order, or Payment databases.

## Initial structure

```text
config/                    # Django project configuration
inventory/                 # Django application
├── api/
├── application/
├── domain/
├── infrastructure/
└── migrations/
manage.py
requirements.txt
```
