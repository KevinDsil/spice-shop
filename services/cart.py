import redis
import requests
from flask import Flask, jsonify, request
from prometheus_client import CollectorRegistry
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
@app.get("/healthz")
def healthz():
    return {"status": "ok"}
PrometheusMetrics(app, registry=CollectorRegistry())
r = redis.Redis(host="redis", decode_responses=True)
TTL = 60 * 60  # carts expire after an hour of inactivity

def key(cid):
    return f"cart:{cid}"

def read(cid):
    return {k: int(v) for k, v in r.hgetall(key(cid)).items()}

@app.get("/cart/<cid>")
def get_cart(cid):
    return jsonify(items=read(cid))

@app.post("/cart/<cid>")
def add(cid):
    body = request.get_json(silent=True) or {}
    pid, qty = body.get("product_id"), body.get("qty", 1)
    if type(pid) is not int or type(qty) is not int or not 1 <= qty <= 20:
        return jsonify(error="Send product_id and a qty from 1 to 20"), 400
    # service-to-service call: does this product exist?
    if requests.get(f"http://products:8000/products/{pid}", timeout=3).status_code != 200:
        return jsonify(error="No such product"), 404
    r.pipeline().hincrby(key(cid), pid, qty).expire(key(cid), TTL).execute()
    return jsonify(items=read(cid))

@app.delete("/cart/<cid>")
def clear(cid):
    r.delete(key(cid))
    return jsonify(items={})

@app.post("/internal/cart/<cid>/take")
def take(cid):
    # read and delete atomically, so a double click can't order twice
    items, _ = r.pipeline().hgetall(key(cid)).delete(key(cid)).execute()
    return jsonify(items={k: int(v) for k, v in items.items()})

@app.post("/internal/cart/<cid>/restore")
def restore(cid):
    p = r.pipeline()
    for pid, qty in request.json["items"].items():
        p.hincrby(key(cid), pid, qty)
    p.expire(key(cid), TTL).execute()
    return jsonify(ok=True)
