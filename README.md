# The Spice Counter — Microservices E-Commerce Platform

A three-tier e-commerce microservices application built with Python/Flask, polyglot persistence (Redis, PostgreSQL, MongoDB), Nginx reverse proxying, and a DevSecOps GitHub Actions pipeline publishing to GHCR.

## Architecture

- **Web Tier:** Non-root Nginx reverse proxy serving the frontend and routing `/api/*` traffic to internal services.
- **Service Tier:** Separate Flask/Gunicorn services for `products`, `cart`, and `orders` communicating over HTTP.
- **Data Tier:**
  - **Redis:** Temporary shopping carts with TTL expiration.
  - **PostgreSQL:** Product catalog and inventory stock.
  - **MongoDB:** Order documents with nested line items.

> _Architecture diagram placeholder: add diagram once generated._

## Key Engineering Highlights

- **Checkout & Compensating Actions:** Order placement atomically takes the cart, reserves inventory in `products`, and writes the order to `orders`; failures release reserved stock and restore the cart.
- **Observability & Probes:** Services expose `/healthz` for liveness/readiness checks and `/metrics` via `prometheus-flask-exporter` using per-service registries.
- **CI/CD & Security Gates:** GitHub Actions runs Gitleaks history scanning, `pytest` unit tests (with `fakeredis` and mocks), Trivy image scans (blocking fixable `HIGH`/`CRITICAL` findings), and publishes `spice-shop-services` and `spice-shop-web` to GHCR on `main`, gated by branch rulesets.

## Local Run

```bash
docker compose up --build
# Open http://localhost:8080
```

## Testing

```bash
cd services
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest fakeredis
python -m pytest
```

## Screenshots

- _Add screenshot: running Compose stack / checkout & order history table._
- _Add screenshot: GitHub Actions CI run & GHCR packages._