# shop_service

Store service for the Sweet Story / Torty pastry shop: catalog of recipes, fillings, and decorations; price calculation; order placement; pickup date availability; and admin functions. Written in FastAPI. Works together with `user_service` (authorization) and the Next.js frontend.

## Features

- Catalog of active fillings, decorations, and recipes
- Creating, updating, and soft-deleting recipes (admin only)
- Preliminary cake price calculation
- Order placement with server-side price re-validation (`expected_price`)
- Pickup date availability calendar and daily order limit
- "My orders" list for the user
- For admins: order list with filters and search, order details, status updates, dashboard summary

## Stack

Python 3.13 · FastAPI · SQLAlchemy 2 (async) + asyncpg · PostgreSQL · Alembic · PyJWT · Poetry · Docker

## Architecture

Layers (Clean Architecture):

```
src/
  presentation/   FastAPI endpoints, Pydantic schemas, authorization dependencies
  application/    use cases, DTOs, repository interfaces
  domain/         business rules: price, pickup date, statuses, constants
  infrastructure/ DB (models, repositories), JWT verification, Redis client
  config/         settings and logging
alembic/          migrations (including seed data: fillings, decorations, recipes)
```

## Authorization

The service **does not issue tokens itself**. Sign-in and registration are handled by `user_service`, which sets the `access_token` cookie (RS256 JWT). `shop_service` verifies it with the **public key**. The private key is stored only in `user_service`.

- Endpoints without authorization: catalog, price calculation, date availability.
- Sign-in required: order creation, "My orders".
- `admin` role required (`role=admin` in the token): recipe management, order list and details, status updates, dashboard. Otherwise, the response is 403.

## API

All routes start with `/v1`.

| Method | Path | Access | Description |
|---|---|---|---|
| GET | `/v1/healthcheck` | everyone | Checks that the service is alive |
| GET | `/v1/fillings` | everyone | Active fillings |
| GET | `/v1/decorations` | everyone | Active decorations |
| GET | `/v1/recipes` | everyone | List of recipes |
| GET | `/v1/recipes/{id}` | everyone | Single recipe |
| POST | `/v1/recipes` | admin | Create a recipe |
| PATCH | `/v1/recipes/{id}` | admin | Update a recipe |
| DELETE | `/v1/recipes/{id}` | admin | Delete (deactivate) a recipe |
| POST | `/v1/orders/total_price` | everyone | Price calculation |
| GET | `/v1/orders/availability` | everyone | Date availability (`date_from`, `date_to`) |
| POST | `/v1/orders` | signed in | Create an order |
| GET | `/v1/orders/me` | signed in | My orders |
| GET | `/v1/orders` | admin | All orders (status filter, search, pagination) |
| GET | `/v1/orders/{id}` | admin | Order details |
| PATCH | `/v1/orders/{id}/status` | admin | Change status |
| GET | `/v1/dashboard/summary` | admin | Dashboard summary |

Interactive documentation: `/docs` (Swagger).

## Business rules

- No more than **3 orders per day** (`MAX_ORDERS_PER_DAY`).
- Pickup no earlier than **1 day** after the order.
- The calendar can be requested for no more than **62 days**.
- Store timezone: `Europe/Minsk`.
- Order statuses: `new` → `confirmed` → `ready` → `done`, and `cancelled`.
- The price is calculated on the server: `weight × price per kg + decoration`. If it differs from the client's `expected_price`, the server returns 409.

Constant values are in `src/domain/constants.py`.

## Local setup with Docker

1. Put the **public** key from `user_service` into `keys/public.pem` (the private key is not needed here).
2. Create the settings file:

   ```bash
   cp .env.template .env.docker
   ```

   For Docker, replace `localhost` with `pg`, e.g. `postgresql+asyncpg://user:password@pg:5432/shop_service`, and set `PG_NAME`, `PG_USER`, `PG_PASS`.

3. Start:

   ```bash
   docker compose up -d --build
   docker compose exec app alembic upgrade head
   ```

4. Verification:

   ```bash
   curl http://127.0.0.1:8006/v1/healthcheck
   ```

Local ports: service — `8006`, Postgres — `5437`.

## Local setup without Docker

```bash
poetry install
cp .env.template .env      # fill in the values
alembic upgrade head       # from the project root
cd src
uvicorn main:app --reload --port 8006
```

## Environment variables

Prefix `CONFIG__`, nesting via `__`.

| Variable | Description |
|---|---|
| `CONFIG__DB__URL` | PostgreSQL connection: `postgresql+asyncpg://user:pass@host:5432/db` |
| `CONFIG__JWT__PUBLIC_KEY_PATH` | Path to the `user_service` public key (relative to the project root or absolute) |
| `CONFIG__REDIS__URL` | Redis address. Required for startup, but the code currently uses Redis only to create a client |
| `CONFIG__CORS__ORIGINS` | Comma-separated list of origins. Needed only if the frontend calls the API directly |

`.env`, `.env.docker`, and `keys/` must not be committed to Git.

## Deployment (Northflank)

1. Create a **Combined service** from the repository, built from the `Dockerfile`, with public HTTP port **8000**.
2. Database: a separate Postgres database for this service (not the same one as `user_service`, otherwise the `alembic_version` tables will collide). In `CONFIG__DB__URL`, use the `postgresql+asyncpg://` driver; if TLS is required, add `?ssl=require`.
3. Add the public JWT key as a **Secret file** and mount it at an absolute path, e.g. `/run/secrets/public.pem`. Set it in `CONFIG__JWT__PUBLIC_KEY_PATH`. The key must be the **same** as in `user_service`.
4. Set `CONFIG__REDIS__URL` (can be the same Redis as `user_service`).
5. Run migrations once: a job with `alembic upgrade head`. They also add the initial fillings, decorations, and recipes.
6. Check `https://<service-address>/v1/healthcheck`.
7. In the frontend, set the service address as `SHOP_SERVICE_URL` (without `/v1`) and Redeploy.

## Security

- Tokens are verified with the public key, so they cannot be forged without the private key.
- All mutating catalog and order endpoints are protected by server-side `admin` role checks. Frontend checks are only for the UI.
- The price is not taken from the client: the server calculates it itself and compares it with the expected price.
- The private key and `.env*` files are not stored in Git.
