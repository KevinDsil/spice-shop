# The Spice Counter — Microservices E-Commerce Platform

A three-tier e-commerce microservices application built with Python/Flask, polyglot persistence (Redis, PostgreSQL, MongoDB), Nginx reverse proxying, and a DevSecOps GitHub Actions pipeline publishing to GHCR.

## Architecture

- **Web Tier:** Non-root Nginx reverse proxy serving the frontend and routing `/api/*` traffic to internal services.
- **Service Tier:** Separate Flask/Gunicorn services for `products`, `cart`, and `orders` communicating over HTTP.
- **Data Tier:**
  - **Redis:** Temporary shopping carts with TTL expiration.
  - **PostgreSQL:** Product catalog and inventory stock.
  - **MongoDB:** Order documents with nested line items.

```mermaid
flowchart TB
  User["Browser"] --> Nginx["Nginx Reverse Proxy<br/>(non-root, /api/*)"]

  Nginx --> Products["Flask: products<br/>(/healthz, /metrics)"]
  Nginx --> Cart["Flask: cart<br/>(/healthz, /metrics)"]
  Nginx --> Orders["Flask: orders<br/>(/healthz, /metrics)"]

  Cart <--> Redis[("Redis<br/>TTL Carts")]
  Products <--> PG[("PostgreSQL<br/>Catalog & Stock")]
  Orders <--> Mongo[("MongoDB<br/>Order Docs")]

  subgraph CI["GitHub Actions CI (PR & main)"]
    GL["Gitleaks"] --> PT["pytest"] --> TV["Trivy Scan"] --> GHCR["GHCR Images<br/>(spice-shop-services & web)"]
  end
```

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

<img width="1791" height="743" alt="Pasted image (6)" src="https://github.com/user-attachments/assets/a6a3b322-8fe0-464b-affa-e3ee4d317d3b" />

<img width="1871" height="524" alt="image" src="https://github.com/user-attachments/assets/47c2d3d5-f5ca-4dda-bd75-91a7c5a1e0c4" />
