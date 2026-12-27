import base64
import hashlib
import logging
import os
import re
import uuid
from datetime import datetime
from functools import cache

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from data.menu import (
    DELIVERY_FEE,
    GST_RATE,
    PLATFORM_FEE,
    RESTAURANTS,
    all_items_by_id,
    get_restaurant,
)

logger = logging.getLogger(__name__)

app = Flask(__name__)

_secret_key = os.environ.get("SECRET_KEY")
if not _secret_key:
    raise RuntimeError(
        "SECRET_KEY environment variable is required (it signs the session cookie that "
        "holds the cart). Set it before starting the app -- see .env.example."
    )
app.secret_key = _secret_key

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE", "0") == "1",
)

USER_DISPLAY_NAME = os.environ.get("USER_DISPLAY_NAME", "Sumeet Gaurav")

CONTENT_SECURITY_POLICY = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self'; "
    "font-src 'self'; "
    "img-src 'self' data:; "
    "connect-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "form-action 'self'; "
    "frame-ancestors 'none'"
)


@app.after_request
def set_security_headers(response):
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = (
        "geolocation=(), microphone=(), camera=(), payment=(), usb=()"
    )
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Embedder-Policy"] = "credentialless"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers.setdefault("Content-Security-Policy", CONTENT_SECURITY_POLICY)

    if request.endpoint != "static":
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"

    return response

ITEMS_BY_ID = all_items_by_id()


@cache
def sri_hash(static_relpath):
    file_path = os.path.join(app.static_folder, static_relpath)
    with open(file_path, "rb") as f:
        digest = hashlib.sha384(f.read()).digest()
    return "sha384-" + base64.b64encode(digest).decode("ascii")


app.jinja_env.globals["sri_hash"] = sri_hash


def get_cart():
    return session.setdefault("cart", {})


def bill_summary(cart):
    item_total = 0
    lines = []
    for item_id, qty in cart.items():
        item = ITEMS_BY_ID.get(item_id)
        if not item:
            continue
        line_total = item["price"] * qty
        item_total += line_total
        lines.append({**item, "qty": qty, "line_total": line_total})

    delivery_fee = DELIVERY_FEE if item_total else 0
    platform_fee = PLATFORM_FEE if item_total else 0
    gst = round(item_total * GST_RATE)
    grand_total = item_total + delivery_fee + platform_fee + gst

    return {
        "lines": lines,
        "item_total": item_total,
        "delivery_fee": delivery_fee,
        "platform_fee": platform_fee,
        "gst": gst,
        "grand_total": grand_total,
        "count": sum(cart.values()),
    }


@app.context_processor
def inject_globals():
    return {
        "cart_count": sum(get_cart().values()),
        "user_display_name": USER_DISPLAY_NAME,
    }


SEARCH_QUERY_RE = re.compile(r"[^a-z0-9 ]+")


@app.route("/")
def index():
    raw_query = request.args.get("q", "")[:50].strip().lower()
    query = SEARCH_QUERY_RE.sub("", raw_query)
    restaurants = RESTAURANTS
    if query:
        restaurants = [
            r for r in RESTAURANTS
            if query in r["name"].lower() or query in r["cuisine"].lower()
        ]
    return render_template("index.html", restaurants=restaurants, query=query)


@app.route("/restaurant/<restaurant_id>")
def restaurant_detail(restaurant_id):
    restaurant = get_restaurant(restaurant_id)
    if not restaurant:
        return redirect(url_for("index"))
    cart = get_cart()
    return render_template("restaurant.html", restaurant=restaurant, cart=cart)


@app.route("/cart/add", methods=["POST"])
def cart_add():
    data = request.get_json(silent=True) or request.form
    item_id = data.get("item_id")
    if item_id not in ITEMS_BY_ID:
        return jsonify({"error": "item not found"}), 404

    cart = get_cart()
    cart[item_id] = cart.get(item_id, 0) + 1
    session.modified = True
    return jsonify({"cart_count": sum(cart.values()), "qty": cart[item_id]})


@app.route("/cart/decrease", methods=["POST"])
def cart_decrease():
    data = request.get_json(silent=True) or request.form
    item_id = data.get("item_id")
    cart = get_cart()
    if item_id in cart:
        cart[item_id] -= 1
        if cart[item_id] <= 0:
            del cart[item_id]
        session.modified = True
    return jsonify({"cart_count": sum(cart.values()), "qty": cart.get(item_id, 0)})


@app.route("/cart/remove", methods=["POST"])
def cart_remove():
    data = request.get_json(silent=True) or request.form
    item_id = data.get("item_id")
    cart = get_cart()
    cart.pop(item_id, None)
    session.modified = True
    return jsonify({"cart_count": sum(cart.values())})


@app.route("/cart")
def cart_view():
    cart = get_cart()
    summary = bill_summary(cart)
    return render_template("cart.html", summary=summary)


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart = get_cart()
    summary = bill_summary(cart)

    if not summary["count"]:
        return redirect(url_for("index"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        phone_code = request.form.get("phone_code", "").strip()
        phone_number_raw = request.form.get("phone_number", "").strip()
        phone_digits = re.sub(r"\D", "", phone_number_raw)
        address = request.form.get("address", "").strip()
        payment_method = request.form.get("payment_method", "upi")

        errors = {}
        if not full_name:
            errors["full_name"] = "Please enter your full name."
        elif len(full_name) > 80:
            errors["full_name"] = "That name is too long."

        if not re.match(r"^\+\d{1,4}$", phone_code):
            errors["phone_code"] = "Enter a valid country code, e.g. +91."

        if not (6 <= len(phone_digits) <= 14):
            errors["phone_number"] = "Enter a valid phone number."

        if not address:
            errors["address"] = "Please enter a delivery address."

        if errors:
            form_values = {
                "full_name": full_name,
                "phone_code": phone_code,
                "phone_number": phone_number_raw,
                "address": address,
                "payment_method": payment_method,
            }
            return render_template(
                "checkout.html", summary=summary, errors=errors, form_values=form_values
            )

        order_id = "FD" + uuid.uuid4().hex[:8].upper()
        session["last_order"] = {
            "order_id": order_id,
            "summary": summary,
            "full_name": full_name,
            "phone": f"{phone_code} {phone_digits}",
            "address": address,
            "payment_method": payment_method,
            "placed_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        }
        session["cart"] = {}
        session.modified = True
        return redirect(url_for("order_success"))

    form_values = {
        "full_name": "",
        "phone_code": "+91",
        "phone_number": "",
        "address": "Flat 302, Palm Residency, MG Road",
        "payment_method": "upi",
    }
    return render_template("checkout.html", summary=summary, errors={}, form_values=form_values)


@app.route("/order/success")
def order_success():
    order = session.get("last_order")
    if not order:
        return redirect(url_for("index"))
    return render_template("success.html", order=order)


@app.route("/healthz")
def healthz():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    app.run(host=host, port=port, debug=os.environ.get("FLASK_DEBUG", "0") == "1")
