import ipaddress
import json
import logging
import os
import re
import urllib.error
import urllib.request
import uuid
from datetime import datetime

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

USER_DISPLAY_NAME = os.environ.get("USER_DISPLAY_NAME", "Sumeet Gaurav")

ITEMS_BY_ID = all_items_by_id()


def get_client_ip():
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "0.0.0.0"


# Fallback map (ISO 3166-1 alpha-2 -> calling code) used only if the geolocation
# response omits country_calling_code.
COUNTRY_CALLING_CODES = {
    "IN": "+91", "US": "+1", "CA": "+1", "GB": "+44", "AU": "+61", "DE": "+49",
    "FR": "+33", "IT": "+39", "ES": "+34", "BR": "+55", "JP": "+81", "CN": "+86",
    "SG": "+65", "AE": "+971", "PK": "+92", "BD": "+880", "NP": "+977", "LK": "+94",
    "NG": "+234", "ZA": "+27", "MX": "+52", "RU": "+7", "KR": "+82", "NL": "+31",
    "SE": "+46", "CH": "+41", "IE": "+353", "NZ": "+64", "SA": "+966", "ID": "+62",
    "PH": "+63", "TH": "+66", "VN": "+84", "MY": "+60",
}

UNKNOWN_GEO = {"location": "Unknown location", "country_code": None, "calling_code": None}


def lookup_geo(ip):
    """Best-effort "where is this request coming from" — never blocks the page on failure."""
    try:
        ip_obj = ipaddress.ip_address(ip)
        if ip_obj.is_private or ip_obj.is_loopback:
            return {"location": "Local network", "country_code": None, "calling_code": None}
    except ValueError:
        return UNKNOWN_GEO

    try:
        url = f"https://ipapi.co/{ip}/json/"
        with urllib.request.urlopen(url, timeout=1.5) as resp:
            data = json.loads(resp.read().decode())
        if not data.get("error"):
            parts = [p for p in (data.get("city"), data.get("region"), data.get("country_name")) if p]
            country_code = data.get("country_code")
            calling_code = data.get("country_calling_code") or COUNTRY_CALLING_CODES.get(country_code)
            return {
                "location": ", ".join(parts) if parts else "Unknown location",
                "country_code": country_code,
                "calling_code": calling_code,
            }
    except (urllib.error.URLError, OSError, ValueError, json.JSONDecodeError):
        logger.debug("geo lookup failed for %s", ip, exc_info=True)
    return UNKNOWN_GEO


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
    if "client_geo" not in session:
        ip = get_client_ip()
        session["client_ip"] = ip
        session["client_geo"] = lookup_geo(ip)
        session.modified = True

    client_geo = session.get("client_geo") or UNKNOWN_GEO
    return {
        "cart_count": sum(get_cart().values()),
        "user_display_name": USER_DISPLAY_NAME,
        "client_ip": session.get("client_ip"),
        "client_location": client_geo.get("location"),
        "client_calling_code": client_geo.get("calling_code"),
    }


@app.route("/")
def index():
    query = request.args.get("q", "").strip().lower()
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

    client_geo = session.get("client_geo") or UNKNOWN_GEO
    form_values = {
        "full_name": "",
        "phone_code": client_geo.get("calling_code") or "+91",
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
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "0") == "1")
