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
