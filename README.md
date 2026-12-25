# SG

A Zomato/Swiggy-style food ordering UI built as a single Python (Flask) app —
no separate frontend/backend services, no database. Menu data is static,
the cart lives in the session, and "payment" is simulated to show a success
screen. One container, one process.

## Features

- Restaurant listing with search, restaurant menu pages
- Add to cart / change quantity with instant AJAX updates
- Cart page with live bill breakdown (item total, delivery fee, platform fee, GST)
- Checkout with address + mock payment method, ending in an animated success page
- Responsive, custom-styled UI (no UI framework dependency)

## Run locally

The app refuses to start without a `SECRET_KEY` (it signs the session cookie
that holds the cart) — there is no hardcoded fallback.

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
set SECRET_KEY=some-long-random-value   # Windows cmd; use $env:SECRET_KEY=... in PowerShell
python app.py
```

Visit http://localhost:5000

## Run with Docker

```bash
docker build -t zaika .
docker run -p 5000:5000 -e SECRET_KEY=some-long-random-value zaika
```

## Run with Docker Compose

Copy `.env.example` to `.env` and set a real `SECRET_KEY` first — compose will
refuse to start without it.

```bash
cp .env.example .env   # then edit .env
docker compose up --build
```

## Deploying to AWS (no Kubernetes)

This is a single stateless-ish container (session cart is in a signed cookie,
so any container instance can serve any request) — pick whichever of these is
least operational overhead for you:

- **EC2 (simplest)**: install Docker + the Compose plugin on an EC2 instance,
  `git clone` this repo, `docker compose up -d --build`, open port 80/5000 in
  the security group (put it behind an Nginx/ALB for TLS).
- **ECS on Fargate**: push the image to ECR (`docker build` → `docker tag` →
  `docker push`), define an ECS task from the same image, run as a Fargate
  service behind an Application Load Balancer. No cluster servers to patch,
  still no Kubernetes.
- **Lightsail Containers**: `aws lightsail push-container-image` with this
  Dockerfile is the fastest path if you want AWS to manage the container
  service for you.

In all cases the `docker-compose.yml` here is also useful as the reference
for the container's env vars, port, and healthcheck when you translate it to
an ECS task definition or Lightsail deployment.

## Project structure

```
app.py              Flask routes, cart/session logic, bill calculation
data/menu.py         Static restaurant & menu catalog (the only "data store")
templates/           Jinja2 HTML templates
static/css/style.css Zomato/Swiggy-inspired styling
static/js/main.js    Cart +/- buttons via fetch, no page reload for menu updates
Dockerfile
docker-compose.yml
```
