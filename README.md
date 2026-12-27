# SG 🍛

A Zomato/Swiggy-style food ordering UI built as a **single Python (Flask) app** —
no separate frontend/backend services, no database. Menu data is static, the
cart lives in a signed session cookie, and "payment" is simulated to show a
success screen. One container, one process — shipped through a full
DevSecOps CI/CD pipeline onto an AWS EC2 instance.

> Note on the repo name: this repo is named `...-Frontend`, but there is no
> separate backend — Flask serves the HTML, the static assets, and the
> cart/checkout "API" from one process. Treat "frontend" here as "the UI
> layer", not "calls a separate backend service".

## Index

1. [Architecture & DevSecOps Pipeline (Diagrams)](#1-architecture--devsecops-pipeline-diagrams)
2. [Prerequisites](#2-prerequisites)
3. [What This App Is](#3-what-this-app-is)
4. [Technology Stack](#4-technology-stack)
5. [Folder Structure](#5-folder-structure)
6. [Dependencies](#6-dependencies)
7. [Deployment Flow — Dockerfile, Compose & EC2](#7-deployment-flow--dockerfile-compose--ec2)
8. [Dockerfile — Line by Line](#8-dockerfile--line-by-line)
9. [Running the Pushed Image Yourself on EC2 (Ubuntu / Amazon Linux)](#9-running-the-pushed-image-yourself-on-ec2-ubuntu--amazon-linux)
10. [DevSecOps Pipeline Stages — Why Each One Exists](#10-devsecops-pipeline-stages--why-each-one-exists)

---

## 1. Architecture & DevSecOps Pipeline (Diagrams)

### 1.1 System design — what runs where

```mermaid
flowchart LR
    U["Browser<br/>(User)"] -->|"HTTP :5000<br/>(put behind Nginx/ALB for TLS)"| EC2

    subgraph EC2["AWS EC2 Instance"]
        direction TB
        subgraph CTR["Docker Container: online-food-delivery-frontend"]
            direction TB
            G["Gunicorn<br/>3 worker processes"] --> F["Flask app (app.py)<br/>routes, cart logic,<br/>bill calculation, security headers"]
            F --> J["Jinja2 templates<br/>(templates/*.html)"]
            F --> ST["Static assets<br/>(css / js / img / video)"]
            F --> MN["data/menu.py<br/>in-memory restaurant & menu catalog"]
            F -.->|"signed cookie\n(SECRET_KEY)"| SESS[("Session = Cart")]
        end
        RUN["Self-hosted GitHub Actions runner\n(lives on this same EC2 host)"]
    end

    DH[("Docker Hub\n<user>/online-food-delivery-frontend:latest")] -->|docker pull| EC2
    RUN -->|"SSH-triggered docker run"| CTR
```

- No database anywhere — `data/menu.py` *is* the data layer, loaded into memory once per worker.
- The cart is **not** stored server-side; it's inside the signed cookie the browser sends back on every request. That's what makes the container stateless/replaceable.
- The GitHub Actions runner for the deploy and DAST steps runs **on the EC2 box itself** (`runs-on: self-hosted`), which is why those workflows can simply call `localhost:5000`.

### 1.2 DevSecOps deployment pipeline

```mermaid
flowchart TD
    A["Developer: git push to master"] --> B["Secret Scanning<br/>(Gitleaks)"]
    B --> C["Trivy Filesystem Scan<br/>(repo + deps CVEs)"]
    C --> D["Lint + Test<br/>Ruff + pytest<br/>(Python 3.12 / 3.13 / 3.14 matrix)"]
    D --> E["SonarCloud Scan<br/>(SAST / code quality)"]
    E --> F["Docker Build"]
    F --> G["Trivy Image Scan<br/>(CRITICAL/HIGH fixable CVEs fail the build)"]
    G --> H["docker push to Docker Hub"]
    H --> I["Deploy to EC2<br/>(SSH: pull image, stop+remove old\ncontainer, run new one)"]
    I --> J["DAST Scan<br/>OWASP ZAP baseline\nagainst the live container"]

    style B fill:#5b2a2a,color:#fff
    style C fill:#5b2a2a,color:#fff
    style E fill:#5b2a2a,color:#fff
    style G fill:#5b2a2a,color:#fff
    style J fill:#5b2a2a,color:#fff
```

Every red stage is a **security gate** — each workflow is chained with `needs:` in `devsecops-pipeline.yml`, so a failure at any stage stops the pipeline before an insecure build ever reaches production.

---

## 2. Prerequisites

To work with this project at all, in any mode, you need:

- **Git** — to clone the repo.
- **Python 3.12+** and **pip** — only if you want to run the app without Docker.
- **A `SECRET_KEY` value** — the app refuses to start without one (`app.py` raises `RuntimeError` if missing). It signs the session cookie that holds the cart, so it's not optional, even for local runs.

To run it in a container (recommended path):

- **Docker Engine** (20.10+) and the **Docker Compose plugin**.

To deploy it the way this repo's pipeline does:

- An **AWS EC2 instance** (Ubuntu 22.04+ or Amazon Linux 2023), with:
  - Inbound port **22** (SSH) and **5000** (app) open in its security group.
  - **Docker** installed and running.
  - A **self-hosted GitHub Actions runner** registered on that instance (`cd.yml` and `dast_scan.yml` both declare `runs-on: self-hosted` — without a runner registered there, those jobs never start).
- A **Docker Hub account** to host the built image.
- A **SonarCloud account/organization** if you want the `Sonar-Scan` stage to run (it needs a `SONAR_TOKEN`).
- The following configured in the GitHub repo (**Settings → Secrets and variables → Actions**):

  | Name | Kind | Used for |
  |---|---|---|
  | `DOCKERHUB_TOKEN` | Secret | Docker Hub login (CI build/push *and* EC2 pull) |
  | `DOCKER_USERNAME` | Variable | Docker Hub namespace / image name prefix |
  | `APP_SECRET_KEY` | Secret | Injected into the running container as `SECRET_KEY` |
  | `EC2_HOST` | Secret | SSH target for deploy & DAST steps |
  | `EC2_USERNAME` | Secret | SSH user on the EC2 box |
  | `EC2_SSH_KEY` | Secret | Private key for SSH |
  | `SONAR_TOKEN` | Secret | SonarCloud authentication |

---

## 3. What This App Is

Reading through the repo: this is a **Zomato/Swiggy-style food ordering demo**, built deliberately small — one Flask service, no database, no microservices — but treated with real production/security discipline. It gives you:

- A restaurant listing page with search (by name/cuisine).
- Per-restaurant menu pages.
- Add-to-cart / change-quantity with instant AJAX updates (no page reload).
- A cart page with a live bill breakdown: item total, delivery fee, platform fee, GST.
- A checkout flow (name, phone, address, mock payment method) with server-side form validation, ending in an animated order-success page.
- A responsive, hand-styled UI with a light/dark theme toggle — no CSS/JS framework.
- A `/healthz` endpoint used by Docker's `HEALTHCHECK`, Compose's healthcheck, and the DAST workflow's "wait until the app is up" polling loop.
- Security headers on every response (CSP, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, COOP/COEP/CORP) and Subresource Integrity (SRI) hashes computed for static files and injected into templates.

In short: it's a portfolio-style project whose actual point is demonstrating a **correct, security-conscious DevSecOps pipeline** around a small, honest app — not the app's business complexity.

---

## 4. Technology Stack

Each layer, and what it's doing:

| Layer | Technology | Role |
|---|---|---|
| **Language / runtime** | Python 3.12 (CI also tests 3.13, 3.14) | Runs the whole application. |
| **Web framework** | Flask 3.0.3 | Routing (`@app.route`), request/response handling, cookie-based sessions, error handling. |
| **Templating** | Jinja2 (ships with Flask) | Server-side rendering of `templates/*.html` into the HTML sent to the browser. |
| **Application server** | Gunicorn 22.0.0 | Production WSGI server — replaces Flask's dev server inside the container; runs 3 worker processes bound to `0.0.0.0:$PORT`. |
| **Frontend** | Hand-written HTML/CSS + vanilla JS (`static/`) | UI rendering, cart +/- buttons via `fetch()`, checkout form validation, theme toggle. No React/Vue/build step — the browser gets plain assets. |
| **Data layer** | `data/menu.py` (in-memory Python literals) | The entire "database" — restaurant list and menu items, loaded once into memory. No SQL/NoSQL store. |
| **State / session** | Flask's signed cookie session | Holds the cart (`session["cart"]`) and the last placed order, signed with `SECRET_KEY`; nothing is kept server-side, so any container replica can serve any request. |
| **Security (in-app)** | Custom `@app.after_request` hook in `app.py` | Sets CSP and other hardening headers on every response; computes SHA-384 SRI hashes for static assets. |
| **Containerization** | Docker (`python:3.12-slim`), Docker Compose | Packages the app + runtime into one reproducible image; Compose orchestrates it locally/on a single EC2 host. |
| **CI** | GitHub Actions | Lint, test, scan, build, scan again, push, deploy, scan the live app — see §10. |
| **Code quality / SAST** | Ruff (lint), SonarCloud (static analysis) | Catches style issues, bugs, code smells, and security hotspots before merge. |
| **Software composition / vuln scanning** | Trivy (filesystem scan + image scan) | Finds known CVEs in dependencies and in the final built image. |
| **Secret scanning** | Gitleaks | Blocks commits/pushes that contain leaked credentials or keys. |
| **DAST** | OWASP ZAP (baseline scan) | Black-box scan of the *actually running* deployed app for runtime web vulnerabilities. |
| **Registry** | Docker Hub | Stores the built, scanned image (`<DOCKER_USERNAME>/online-food-delivery-frontend:latest`). |
| **Compute / hosting** | AWS EC2 | Hosts both the running container and the self-hosted GitHub Actions runner that performs the deploy + DAST steps. |
| **Testing** | pytest | Unit/route tests in `tests/`, run across a 3-version Python matrix. |

---

## 5. Folder Structure

```
.
├── .github/
│   └── workflows/
│       ├── devsecops-pipeline.yml   Orchestrator — chains every workflow below with `needs:`
│       ├── secret_scan.yml          Gitleaks secret scan
│       ├── trivy_fs_scan.yml        Trivy filesystem (dependency) vulnerability scan
│       ├── lint_test.yml            Ruff lint + pytest, matrix across Python 3.12/3.13/3.14
│       ├── sonar_scan.yml           SonarCloud static analysis
│       ├── docker.yml               Docker build → Trivy image scan → push to Docker Hub
│       ├── cd.yml                   SSH deploy of the new image to EC2
│       └── dast_scan.yml            OWASP ZAP baseline scan against the live EC2 app
├── data/
│   ├── __init__.py                  Marks `data` as a Python package
│   └── menu.py                      Static restaurant & menu catalog — the only "data store"
├── templates/                       Jinja2 HTML templates
│   ├── base.html                    Shared layout (nav, theme toggle, SRI-hashed assets)
│   ├── index.html                   Restaurant listing + search
│   ├── restaurant.html              Single restaurant's menu
│   ├── cart.html                    Cart + live bill breakdown
│   ├── checkout.html                Address/payment form + validation errors
│   └── success.html                 Animated order-confirmation page
├── static/
│   ├── css/style.css                Zomato/Swiggy-inspired styling, light/dark theme
│   ├── js/main.js                   Cart AJAX (+/-), checkout form validation
│   ├── js/theme-init.js             Applies saved theme before first paint (avoids flash)
│   ├── img/                         Restaurant card images, hero image, logo
│   └── video/                       Background/promo videos
├── tests/                           pytest suite
│   ├── conftest.py                  Flask app/test-client fixtures
│   ├── test_cart.py
│   ├── test_checkout.py
│   ├── test_health.py
│   └── test_routes.py
├── app.py                           Flask app: routes, cart/session logic, bill calc, security headers
├── Dockerfile                       Container image definition (see §8)
├── docker-compose.yml               Local/single-host orchestration, env wiring, healthcheck
├── requirements.txt                 Runtime dependencies (Flask, gunicorn)
├── requirements-dev.txt             Adds pytest for testing
├── sonar-project.properties         SonarCloud project config
├── .env.example                     Sample env vars for local/Compose runs
├── .dockerignore / .gitignore
└── README.md
```

---

## 6. Dependencies

**Runtime** (`requirements.txt`) — installed inside the Docker image and used to actually serve traffic:

| Package | Version | Why |
|---|---|---|
| `Flask` | 3.0.3 | Web framework — routing, templating, sessions. |
| `gunicorn` | 22.0.0 | Production WSGI server that runs the Flask app in the container. |

**Development/test** (`requirements-dev.txt`) — installed only in CI / local dev, never shipped in the production image:

| Package | Version | Why |
|---|---|---|
| *(includes `requirements.txt`)* | — | Tests import and exercise the real app. |
| `pytest` | 8.3.3 | Test runner for `tests/`. |

**Linting** — `ruff` is installed ad hoc in `lint_test.yml` (`pip install ... ruff`), not pinned in a requirements file.

**Third-party GitHub Actions** used across the workflows:

| Action | Used in | Purpose |
|---|---|---|
| `actions/checkout` | all workflows | Clone the repo onto the runner. |
| `actions/setup-python` | `lint_test.yml` | Install the matrixed Python version. |
| `docker/login-action` | `docker.yml` | Authenticate to Docker Hub before build/push. |
| `docker/setup-buildx-action` | `docker.yml` | Enable Buildx for the image build. |
| `docker/build-push-action` | `docker.yml` | Build the image (push deferred until after the scan). |
| `aquasecurity/trivy-action` | `trivy_fs_scan.yml`, `docker.yml` | Filesystem and image vulnerability scanning. |
| `gitleaks/gitleaks-action` | `secret_scan.yml` | Secret scanning. |
| `SonarSource/sonarqube-scan-action` | `sonar_scan.yml` | SonarCloud SAST scan. |
| `appleboy/ssh-action` | `cd.yml`, `dast_scan.yml` | SSH into the EC2 host and run deploy/scan scripts. |
| `appleboy/scp-action` | `dast_scan.yml` | Copies the ZAP report files back from EC2 onto the runner. |
| `actions/upload-artifact` | `dast_scan.yml` | Attaches the ZAP report to the workflow run as a downloadable artifact. |
| `ghcr.io/zaproxy/zaproxy` (container, not an Action) | `dast_scan.yml` | Runs the OWASP ZAP baseline scan itself. |

---

## 7. Deployment Flow — Dockerfile, Compose & EC2

There are two ways this app reaches a server; the pipeline uses the first.

### 7.1 Automated path — what actually happens on every push to `master`

1. **Trigger** — `devsecops-pipeline.yml` fires on `push` to `master`.
2. **Quality/security gates run first**, each depending on the previous one succeeding (`Secret-Scanning` → `Trivy-FS-Scan` → `Code-Linter-and-Test` → `Sonar-Scan`). If any fails, the pipeline stops — no image is ever built from code that failed a gate.
3. **`Docker-Build-and-Push` (`docker.yml`)**:
   - Checks out the code.
   - Logs into Docker Hub.
   - Sets up Buildx.
   - Builds the image **locally only** (`push: false`, `load: true`) and tags it `<DOCKER_USERNAME>/online-food-delivery-frontend:latest`.
   - Runs a **Trivy image scan** against that freshly built image — if it contains a fixable CRITICAL/HIGH CVE, the job fails here and the image is never pushed.
   - Only after the scan passes: `docker push` the image to Docker Hub.
4. **`Deploy-to-EC2` (`cd.yml`)** — runs on the **self-hosted runner that lives on the EC2 instance itself**:
   - SSHes into the EC2 host (via `appleboy/ssh-action`, using `EC2_HOST`/`EC2_USERNAME`/`EC2_SSH_KEY`).
   - On that host: logs into Docker Hub, `docker pull`s the new image, stops and removes the old `online-food-delivery-frontend` container (ignoring errors if it doesn't exist yet), then `docker run -d` a new one — named, restart-policy set, port 5000 published, `SECRET_KEY` passed in from `APP_SECRET_KEY`.
   - Prunes images older than 48h so the EC2 disk doesn't fill up over repeated deploys.
5. **`DAST-Scan` (`dast_scan.yml`)** — also on the self-hosted runner: polls `http://localhost:5000/healthz` for up to 60s, **failing the job** if the app never comes up (that's a deployment problem, not a scan finding). Once healthy, it runs an OWASP ZAP baseline scan against the container right there on the box. The scan itself is **report-only** — a ZAP finding never fails the pipeline — and the HTML/JSON report is copied back from EC2 and uploaded as a downloadable artifact on the workflow run.

### 7.2 Manual path — standing it up yourself with Docker Compose

If you're not using the pipeline (e.g. first-time setup on a fresh EC2 box, or local testing):

1. Install Docker + the Compose plugin on the target machine.
2. `git clone` this repository.
3. `cp .env.example .env`, then edit `.env` and set a real `SECRET_KEY` (Compose refuses to start without one — see the `:?` guard in `docker-compose.yml`).
4. `docker compose up -d --build` — this builds the image from the local `Dockerfile`, tags it `sg:latest`, and starts it with the healthcheck, restart policy, and port mapping already defined in `docker-compose.yml`.
5. Open port 5000 (or whatever you map `APP_PORT` to) in the EC2 security group, and put it behind Nginx/an ALB if you need TLS.

`docker-compose.yml` is also useful as a reference (env vars, port, healthcheck) if you ever translate this to ECS Fargate or Lightsail Containers instead of plain EC2.

---

## 8. Dockerfile — Line by Line

```dockerfile
FROM python:3.12-slim
```
Base image: official Python 3.12 on a **slim** Debian base. Slim keeps the image small and reduces the attack surface (fewer OS packages = fewer potential CVEs) compared to the full `python:3.12` image — directly relevant to the Trivy image scan passing.

```dockerfile
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000
```
- `PYTHONDONTWRITEBYTECODE=1` — stops Python writing `.pyc` files into the image/container filesystem; nothing to gain from caching bytecode in a short-lived container layer.
- `PYTHONUNBUFFERED=1` — makes stdout/stderr unbuffered, so `print`/logging output appears immediately in `docker logs` instead of being buffered and possibly lost.
- `PORT=5000` — default port, overridable at `docker run -e PORT=...`; both the app (`app.py`) and Gunicorn (`CMD` below) read this.

```dockerfile
WORKDIR /app
```
Sets `/app` as the working directory for every subsequent instruction (`COPY`, `RUN`, the final `CMD`), and creates it if missing.

```dockerfile
RUN useradd --create-home appuser
```
Creates a dedicated non-root user. Relevance: running the app as root inside a container is a well-known security anti-pattern — a container-escape or RCE bug then runs as root. This line exists so the app can later drop privileges (`USER appuser`).

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
```
Copies **only** the dependency manifest first, then installs it, *before* copying the rest of the source. Relevance: Docker layer caching — as long as `requirements.txt` doesn't change, this expensive layer is cached across rebuilds, so changing application code doesn't force a full `pip install` every time. `--no-cache-dir` avoids pip's download cache bloating the image.

```dockerfile
COPY . .
```
Copies the rest of the application source (app.py, templates/, static/, data/, etc.) into `/app`. Done after the dependency install specifically to preserve that cache layer.

```dockerfile
RUN chown -R appuser:appuser /app
USER appuser
```
Hands ownership of everything just copied to `appuser`, then switches the container's effective user to `appuser` for every instruction from here on, including the final `CMD`. Relevance: this is the actual privilege drop — from this point the process runs unprivileged, limiting blast radius if the app is ever compromised.

```dockerfile
EXPOSE $PORT
```
Documents that the container listens on the port named by `$PORT` (5000 by default). This is metadata only — it doesn't publish the port by itself; `-p 5000:5000` on `docker run` (or the `ports:` entry in Compose) does that.

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT', '5000') + '/healthz')" || exit 1
```
Tells Docker how to probe the container's own health: every 30s, hit `/healthz` from inside the container; allow 3s for a response; give the app 5s to boot before the first check counts. If the request fails, the command exits non-zero and Docker marks the container `unhealthy`. Relevance: this is what `docker ps` health status reflects, and it's exactly what `docker-compose.yml`'s own `healthcheck:` block mirrors — it's also what the DAST workflow polls for externally via `/healthz` before scanning.

```dockerfile
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:$PORT --workers 3 --access-logfile - app:app"]
```
The container's actual entrypoint. Runs it through `sh -c` so `$PORT` gets shell-expanded, and `exec`s Gunicorn so it becomes PID 1 (receives signals like `SIGTERM` directly — important for clean shutdowns, e.g. on `docker stop`). Flags:
- `--bind 0.0.0.0:$PORT` — listen on all interfaces inside the container, on the configured port.
- `--workers 3` — run 3 worker processes to handle concurrent requests.
- `--access-logfile -` — send access logs to stdout, so they show up in `docker logs`.
- `app:app` — load the Flask instance named `app` from the module `app.py`.

---

## 9. Running the Pushed Image Yourself on EC2 (Ubuntu / Amazon Linux)

If someone just wants to pull the image this pipeline pushes to Docker Hub and run it on their own EC2 box, from a blank instance:

**1. Launch the instance and open ports** — Ubuntu 22.04+/24.04 or Amazon Linux 2023, and in its Security Group allow inbound TCP `22` (SSH, restrict the source to your own IP rather than `0.0.0.0/0`) and `5000` (the app, open to `0.0.0.0/0` so it's reachable from outside the instance).

**2. SSH into the instance:**
```bash
ssh -i your-key.pem ubuntu@<ec2-public-ip>        # Ubuntu
ssh -i your-key.pem ec2-user@<ec2-public-ip>      # Amazon Linux
```

**3. Install Docker.**

Ubuntu:
```bash
sudo apt update
sudo apt install -y docker.io
sudo systemctl enable --now docker
```

Amazon Linux 2023:
```bash
sudo yum install -y docker
sudo systemctl enable --now docker
```

**4. (Optional) Run Docker without `sudo`:**
```bash
sudo usermod -aG docker $USER
newgrp docker   # or log out/in for the group change to take effect
```

**5. Log in to Docker Hub** (only required if the image is private):
```bash
docker login -u <dockerhub-username>
```

**6. Pull the image:**
```bash
docker pull <dockerhub-username>/online-food-delivery-frontend:latest
```

**7. Run the container** — note `SECRET_KEY` is mandatory, the app will not start without it:
```bash
docker run -d \
  --name online-food-delivery-frontend \
  --restart unless-stopped \
  -p 5000:5000 \
  -e SECRET_KEY="some-long-random-value" \
  <dockerhub-username>/online-food-delivery-frontend:latest
```

**8. Verify it's up:**
```bash
docker ps                                   # should show it as "healthy" after ~5-35s
curl http://localhost:5000/healthz          # expect {"status": "ok"}
```
From outside the instance: `http://<ec2-public-ip>:5000`.

**9. Check logs if something's wrong:**
```bash
docker logs -f online-food-delivery-frontend
```

**10. Go inside the running container** (e.g. to inspect files or debug):
```bash
docker exec -it online-food-delivery-frontend bash
# if bash isn't available, fall back to:
docker exec -it online-food-delivery-frontend sh
```
You'll land in `/app` as `appuser` (the non-root user set in the Dockerfile) — not root, by design.

**11. Stop/remove/clean up when needed:**
```bash
docker stop online-food-delivery-frontend
docker rm online-food-delivery-frontend
docker image prune -af --filter "until=48h"   # reclaim space from old/unused images
```

---

## 10. DevSecOps Pipeline Stages — Why Each One Exists

Each stage below is its own reusable workflow (`workflow_call`), chained together by `devsecops-pipeline.yml` with `needs:` so every stage is a hard gate — a failure stops the pipeline before anything insecure moves forward.

| Order | Stage | Workflow File | Runner | Tool | Shift | Significance |
|---|---|---|---|---|---|---|
| 1 | **Secret Scanning** | `secret_scan.yml` | GitHub-hosted (`ubuntu-latest`) | Gitleaks | Shift Left | Scans the full git history for committed secrets (API keys, tokens, credentials). Runs **first** — there's no point scanning code or building an image if a leaked credential is already sitting in the repo; this catches it before anything else even runs. |
| 2 | **Trivy Filesystem Scan** | `trivy_fs_scan.yml` | GitHub-hosted (`ubuntu-latest`) | Trivy (`scan-type: fs`) | Shift Left | Scans the repository/dependency manifests for known CVEs *before* a build is attempted. Fails on fixable CRITICAL/HIGH findings. Cheap, early check that avoids wasting build time on code with known-vulnerable dependencies. |
| 3 | **Lint + Test** | `lint_test.yml` | GitHub-hosted (`ubuntu-latest`) | Ruff + pytest, matrix across Python 3.12/3.13/3.14 | Shift Left | Enforces code style/correctness (Ruff = PEP 8 and common bug patterns) and functional correctness (pytest exercises the actual Flask routes). The version matrix guards against code that accidentally depends on one interpreter's quirks. |
| 4 | **SonarCloud Scan** | `sonar_scan.yml` | GitHub-hosted (`ubuntu-latest`) | SonarQube/SonarCloud scanner | Shift Left | Deeper static analysis than a linter: bugs, code smells, maintainability issues, and security hotspots across the whole codebase, tracked over time on SonarCloud's dashboard. |
| 5 | **Docker Build + Trivy Image Scan + Push** | `docker.yml` | GitHub-hosted (`ubuntu-latest`) | Buildx + Trivy (`scan-type: image`) | Shift Left | Builds the real artifact, then scans the **built image** itself — this catches vulnerabilities introduced by the base OS image or installed packages, which a source-only scan (stage 2) can't see. The image is only pushed to Docker Hub *after* it passes — the registry never holds a scanned-and-failed image. |
| 6 | **Deploy to EC2** | `cd.yml` | **Self-hosted** (runner registered on the EC2 box) | `appleboy/ssh-action` | — | Pulls the now-scanned, now-published image onto the EC2 host and swaps it in for the running container. This is the only stage that touches the production host. |
| 7 | **DAST Scan** | `dast_scan.yml` | **Self-hosted** (runner registered on the EC2 box) | OWASP ZAP baseline | **Shift Right** | Everything before this is static (source or image). This stage attacks the **actually running** application like an outside client would — missing security headers, reflected issues, server misconfigurations — things that only show up once the app is live and serving HTTP. It runs last on purpose: it needs a live target, which is what makes it a **shift-right** check rather than a shift-left one. Findings are report-only (uploaded as a downloadable artifact, never fail the build) — only the app failing its own health check fails this stage. |

**What "Runner" means:** a runner is the actual machine that executes a workflow's steps.
- **GitHub-hosted (`ubuntu-latest`)** — a fresh, ephemeral VM that GitHub spins up, runs the job on, and destroys afterward. No persistent state, no network access to your EC2 box; fine for stages that only need the repo checked out (scanning, linting, building, pushing to Docker Hub).
- **Self-hosted** — a long-lived runner process *you* register and keep running, here installed directly **on the EC2 instance** (see §1.1's diagram). `Deploy to EC2` and `DAST Scan` both require this: `cd.yml` needs to reach the box to deploy, and `dast_scan.yml` needs to hit `localhost:5000` from inside it — neither is reachable from a GitHub-hosted VM. It's also why those two jobs never start until a runner is actually registered and online on that instance (see §2 Prerequisites).

The overall shape is classic **shift-left + shift-right** DevSecOps: catch what you can before a build exists (secrets, known CVEs, code quality) — shift-left — catch what only exists once a build exists (image CVEs), then verify what only shows up once the thing is actually running (DAST) — shift-right — instead of relying on any single check.
