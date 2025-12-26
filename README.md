# operational-events

This Django project ships with two core apps (`events` and `users` under `apps/`) and is ready to run locally via Docker Compose plus a minimal GitHub Actions workflow.

## Requirements

- Docker and the Docker Compose plugin

## Running with Docker Compose

The `Dockerfile` lives at `compose/django/Dockerfile` and `docker-local.yml` defines the `django` and `postgres` services. Follow these steps to bring the stack up:

1. Inspect the `.env` file to ensure variables such as `DJANGO_SECRET_KEY` and the Postgres credentials are set as needed. If it doesn’t exist, create it from `.env.example`:

   ```bash
   cp .env.example .env
   ```

2. Build and start the `django` and `postgres` services (use `-d` to keep them running in the background):

   ```bash
   docker compose -f docker-local.yml up --build -d
   ```

3. Once the stack is up:
   - The app will be available at `http://localhost:8000`.
   - Postgres listens on `localhost:5432`.
   - Your local code is mounted into the container for hot reloading.

4. To stop the services and remove the containers, run:

   ```bash
   docker compose -f docker-local.yml down
   ```

## Seed Data

To reset the database and load demo records (licenses, warehouses, customers, suppliers, items, and test users), run:

```bash
docker compose -f docker-local.yml exec django python manage.py seed_data
```

If you're running the project locally (not in Docker), execute `python manage.py seed_data` from the repo root after activating your environment.

## Admin Login

After seeding demo data, visit `http://localhost:8000/admin/` and use:

- **Email**: `admin@example.com`
- **Password**: `AdminPass123`

The same credentials also work against `/api/login` if you need a token.

## API Endpoints

### Login

`POST /api/login`  
Body example:

```json
{
  "email": "admin@example.com",
  "password": "AdminPass123"
}
```

Response:

```json
{
  "token": "<token>",
  "user": {
    "id": "...",
    "email": "admin@example.com",
    "first_name": "Admin",
    "last_name": "User"
  }
}
```

Use the returned token with `Authorization: Token <token>` to access protected endpoints.

### Events

`POST /api/events`  
Creates an operational event (collection, transfer, sale, or adjustment). Minimal collection example:

```json
{
  "event_type": "collection",
  "license": "<license_id>",
  "warehouse": "<warehouse_id>",
  "item": "<item_id>",
  "supplier": "<supplier_id>",
  "collected_quantity": 10.5
}
```

The response includes the created event with Unix `event_timestamp`, ISO `created_at`, and serialized objects for license, warehouse, item, supplier, etc. Required fields vary depending on `event_type` (e.g., `supplier` + `collected_quantity` for collections, `customer` + `sold_quantity` + `unit_price` for sales, etc.), and validation errors call out the missing pieces explicitly. Remember to include the token in the `Authorization` header when calling this endpoint.
