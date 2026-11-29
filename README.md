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

Products are retailer-independent; each retailer listing links a product to a
retailer and is identified by its SKU within that retailer. Prices use decimal
values rather than floating-point numbers. Price and stock history belong to a
listing; a stock entry without a store represents online availability, and a
missing quantity means the retailer did not provide one. Price history uses the
listing's currency, so changing a listing's currency would make earlier prices
ambiguous. Availability statuses are strings until a shared vocabulary is defined.
Prices have two decimal places. A listing requires its SKU, URL, price, currency,
status and last-checked time; stores require all address and coordinate fields.

Store stock entries must refer to a store belonging to the listing's retailer;
this must be checked when saving stock data. The current schema does not enforce
that cross-table rule. User accounts and price alerts are not implemented yet.

The read-only API provides:

- `GET /products?q=console` for a case-insensitive product-name search, or
  `GET /products/{id}` for one canonical product.
- `GET /retailer-products?product_id=1` to compare listings for a product.
  Optionally filter by `retailer_id`, or use `GET /retailer-products/{id}`.
  Listings include retailer details; prices are JSON strings to preserve decimals.

Both list endpoints accept `offset` (default 0) and `limit` (default 50, maximum
100). Results are ordered by ID. They query the database and do not scrape
retailers. Write endpoints are deferred until access control is decided.
