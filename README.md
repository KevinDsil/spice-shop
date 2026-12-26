# The Spice Counter: three-tier microservices shop

Run: `docker compose up --build`, then open http://localhost:8080

| Tier | Containers |
|---|---|
| Presentation | web (nginx: static page + reverse proxy) |
| Application | products, cart, orders (Flask) |
| Data | db (Postgres: products, orders), redis (carts, 1 h TTL) |

## Who talks to whom
- browser -> web -> products / cart / orders
- cart -> products (does the item exist?)
- orders -> cart (take) -> products (reserve stock) -> Postgres (save order)

If a step fails, orders puts the stock and cart back.

## Known limits (learning project)
No login or payments. Products and orders share one database and user.
Internal endpoints are hidden from nginx but not authenticated.
Rollback is best effort: a crash mid-checkout can lose a cart or strand stock.

## AWS mapping
web: ALB (+ S3/CloudFront) · services: ECS Fargate · db: RDS · redis: ElastiCache
Testing branch protection.
