# Local PostgreSQL development

Each Django service uses its own PostgreSQL database and login role. Credentials belong only in the service's ignored `.env` file; never commit them.

| Service | Database | Role | App port |
| --- | --- | --- | ---: |
| Catalog | `catalog_db` | `catalog_user` | 8001 |
| Order | `order_db` | `order_user` | 8002 |
| Inventory | `inventory_db` | `inventory_user` | 8003 |
| Payment | `payment_db` | `payment_user` | 8004 |

PostgreSQL listens on `127.0.0.1:5432`. Local `postgres` OS peer auth is used for administration. Application logins use `scram-sha-256`.

## Install service dependencies

From each service directory:

```bash
cd services/<service-directory>
source myenv/bin/activate
pip install -r requirements.txt
```

Pinned shared packages include `psycopg[binary]` and `python-dotenv`.

## Environment files

1. Copy the example file: `cp .env.example .env`
2. Generate a unique strong `DB_PASSWORD` and `DJANGO_SECRET_KEY` for that service only.
3. Keep `DB_NAME`, `DB_USER`, `DB_HOST`, and `DB_PORT` aligned with the table above.
4. Restrict permissions: `chmod 600 .env`

Required keys:

```env
DJANGO_DEBUG=True
DJANGO_SECRET_KEY=...
DB_ENGINE=django.db.backends.postgresql
DB_NAME=...
DB_USER=...
DB_PASSWORD=...
DB_HOST=127.0.0.1
DB_PORT=5432
```

`.env` files are Git-ignored. `.env.example` files stay tracked with placeholders only.

## Start and inspect PostgreSQL

```bash
sudo systemctl enable --now postgresql.service
pg_isready
sudo -iu postgres psql -X -c '\l'
sudo -iu postgres psql -X -c '\du'
```

Do not reinstall PostgreSQL, reinitialize the cluster, or overwrite `pg_hba.conf` for this setup. Keep local application connections on `scram-sha-256`; do not add `trust` rules.

## Create roles and databases safely

Run as the PostgreSQL operating-system administrator. These commands do not delete or overwrite existing roles or data. If a database already exists, inspect its owner instead of recreating it.

```bash
sudo -iu postgres psql -X -v ON_ERROR_STOP=1 -c "CREATE ROLE catalog_user LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;"
sudo -iu postgres psql -X -v ON_ERROR_STOP=1 -c "CREATE ROLE order_user LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;"
sudo -iu postgres psql -X -v ON_ERROR_STOP=1 -c "CREATE ROLE inventory_user LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;"
sudo -iu postgres psql -X -v ON_ERROR_STOP=1 -c "CREATE ROLE payment_user LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;"

sudo -iu postgres createdb --owner=catalog_user catalog_db
sudo -iu postgres createdb --owner=order_user order_db
sudo -iu postgres createdb --owner=inventory_user inventory_db
sudo -iu postgres createdb --owner=payment_user payment_db
```

If a role or database already exists, skip that creation command after verifying it is the expected object. Set each role's password so it is never placed in shell history or terminal output. Prefer a temporary restricted SQL file or an interactive `\password` prompt over putting passwords on the command line.

After confirming ownership, restrict database and default-schema access so services cannot use one another's databases:

```sql
REVOKE CONNECT ON DATABASE catalog_db FROM PUBLIC;
GRANT CONNECT ON DATABASE catalog_db TO catalog_user;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO catalog_user;
```

Repeat the same pattern for `order_db`/`order_user`, `inventory_db`/`inventory_user`, and `payment_db`/`payment_user`. Run the schema statements while connected to the corresponding database. Do not grant any service role access to another service's database.

## Verify without exposing passwords

From each service directory, activate its own environment and run:

```bash
python manage.py check
python manage.py check --database default
```

Also confirm password-based TCP login for that service only, for example with `psql` using host `127.0.0.1` and the values from that service's `.env`. Do not test with another service's role or database.

No business migrations are included in this bootstrap; run migrations later when models exist.

## Safe recreation guidance

Do not use `dropdb`, `DROP DATABASE`, or `DROP ROLE` in development setup. To repair a missing object, create only the missing role/database, verify ownership with `\l+` and `\du`, and preserve the existing `pg_hba.conf` backup and SCRAM authentication rules.
