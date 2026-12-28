import os
import psycopg
from psycopg.rows import dict_row
from flask import Flask, jsonify, request
from prometheus_client import CollectorRegistry
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
@app.get("/healthz")
def healthz():
    return {"status": "ok"}
PrometheusMetrics(app, registry=CollectorRegistry())

def db():
    # commits on success, rolls back on exception
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)

@app.get("/products")
def list_products():
    with db() as c:
        return jsonify(c.execute("SELECT * FROM products ORDER BY id").fetchall())

@app.get("/products/<int:pid>")
def get_product(pid):
    with db() as c:
        row = c.execute("SELECT * FROM products WHERE id=%s", (pid,)).fetchone()
    return (jsonify(row), 200) if row else (jsonify(error="No such product"), 404)

# /internal/* is for other services only; nginx never routes to it
@app.post("/internal/reserve")
def reserve():
    items, lines = request.json["items"], []
    with db() as c:
        for pid, qty in sorted(items.items(), key=lambda i: int(i[0])):
            row = c.execute(
                "UPDATE products SET stock=stock-%s WHERE id=%s AND stock>=%s "
                "RETURNING id,name,price", (qty, int(pid), qty)).fetchone()
            if not row:
                c.rollback()
                return jsonify(error="Not enough stock"), 409
            lines.append({**row, "qty": qty})
    return jsonify(lines=lines)

@app.post("/internal/release")
def release():
    with db() as c:
        for pid, qty in request.json["items"].items():
            c.execute("UPDATE products SET stock=stock+%s WHERE id=%s", (qty, int(pid)))
    return jsonify(ok=True)
