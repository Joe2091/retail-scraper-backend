# Retail Scraper Backend

The API uses PostgreSQL through SQLAlchemy and psycopg 3. Run `neon deploy`
to pull `DATABASE_URL` and `DATABASE_URL_UNPOOLED` into `.env.local` (or
`.env` if it already exists). Environment variables take precedence over dotenv
files; `.env.local` takes precedence over `.env`. Keep both files private.
The API uses `DATABASE_URL`; Alembic uses `DATABASE_URL_UNPOOLED` when present,
falling back to `DATABASE_URL` otherwise. Keep both URLs pointed at the same
database and branch.

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Python
3.14 or newer. Run `uv sync`, then `npm run build` to build the Python package.
Start the API with `uv run fastapi dev src/retail_scraper_backend/main.py` and
check `/health/database` for a live database connection. Apply schema migrations
separately with `uv run alembic upgrade head` after reviewing the target branch.
