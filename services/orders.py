import os
from datetime import datetime, timezone
import requests
from flask import Flask, jsonify, request
from pymongo import MongoClient
from prometheus_client import CollectorRegistry
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
@app.get("/healthz")
def healthz():
    return {"status": "ok"}
PrometheusMetrics(app, registry=CollectorRegistry())
CART, PRODUCTS = "http://cart:8000", "http://products:8000"
orders = MongoClient(os.environ["MONGO_URL"], tz_aware=True,
                     serverSelectionTimeoutMS=3000).shop.orders

def post(url, **body):
    return requests.post(url, json=body, timeout=3)

@app.get("/orders")
def history():
    cid = request.args.get("cart_id", "")
    docs = orders.find({"cart_id": cid}).sort("created", -1).limit(20)
    return jsonify([{"id": str(d["_id"]), "lines": d["lines"], "total": d["total"],
                     "created": d["created"].isoformat()} for d in docs])

@app.post("/orders")
def checkout():
    cid = (request.get_json(silent=True) or {}).get("cart_id")
    if not isinstance(cid, str) or not cid.isalnum():
        return jsonify(error="Missing cart_id"), 400
    taken = post(f"{CART}/internal/cart/{cid}/take")
    taken.raise_for_status()
    items = taken.json()["items"]
    if not items:
        return jsonify(error="Your cart is empty"), 400
    reserved = False
    try:
        res = post(f"{PRODUCTS}/internal/reserve", items=items)
        if res.status_code == 409:
            post(f"{CART}/internal/cart/{cid}/restore", items=items)
            return jsonify(res.json()), 409
        res.raise_for_status()
        reserved = True
        lines = res.json()["lines"]
        total = sum(l["price"] * l["qty"] for l in lines)
        oid = orders.insert_one({"cart_id": cid, "lines": lines, "total": total,
                                 "created": datetime.now(timezone.utc)}).inserted_id
    except Exception:
        if reserved:
            post(f"{PRODUCTS}/internal/release", items=items)
        post(f"{CART}/internal/cart/{cid}/restore", items=items)
        raise
    return jsonify(order_id=str(oid), total=total), 201
