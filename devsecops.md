# DevSecOps CI/CD Pipeline

This document describes the GitHub Actions DevSecOps pipeline defined in
[`.github/workflows/devsecops-pipeline.yml`](.github/workflows/devsecops-pipeline.yml),
which orchestrates seven reusable workflows on every push to `master`.

## Pipeline Stages

| # | Stage | Workflow file | Purpose |
|---|-------|----------------|---------|
| 1 | Secret-Scanning | `secret_scan.yml` | Scans full repo history for leaked secrets using Gitleaks |
| 2 | Trivy-FS-Scan | `trivy_fs_scan.yml` | Scans filesystem/dependencies for CRITICAL/HIGH vulnerabilities with Trivy |
| 3 | Code-Linter-and-Test | `lint_test.yml` | Runs Ruff lint + pytest across Python 3.12/3.13/3.14 |
| 4 | Sonar-Scan | `sonar_scan.yml` | Static code quality/security analysis via SonarCloud |
| 5 | Docker-Build-and-Push | `docker.yml` | Builds Docker image, scans it with Trivy, then pushes to DockerHub |
| 6 | Deploy-to-EC2 | `cd.yml` | SSHes into EC2, pulls the new image, restarts the container |
| 7 | DAST-Scan | `dast_scan.yml` | Runs an OWASP ZAP baseline scan against the live deployed app |

Each stage declares `needs:` on the previous one, so they run strictly in
sequence; a failure in stages 1–5 (or the Trivy image scan inside stage 5)
stops the pipeline before anything is deployed.

## Workflow Details

### 1. Secret Scanning (`secret_scan.yml`)
- Checks out full git history (`fetch-depth: 0`) so Gitleaks can inspect past commits, not just the latest.
- Runs `gitleaks/gitleaks-action@v2` to detect hardcoded secrets (API keys, tokens, credentials).

### 2. Trivy Filesystem Scan (`trivy_fs_scan.yml`)
- Checks out code.
- Runs Trivy in `fs` mode against the repo root.
- Fails the job (`exit-code: 1`) on `CRITICAL`/`HIGH` severity findings; ignores vulnerabilities with no available fix (`ignore-unfixed: true`).

### 3. Lint and Test (`lint_test.yml`)
- Matrix job across Python **3.12, 3.13, 3.14**, run in parallel.
- Installs `requirements-dev.txt` plus `ruff`.
- Runs `ruff check .` for linting.
- Runs `python -m pytest` with a dummy `SECRET_KEY=test-secret-key` so the app can initialize in tests.

### 4. SonarCloud Scan (`sonar_scan.yml`)
- Checks out full history (needed for SonarCloud's blame/changeset analysis).
- Runs `SonarSource/sonarqube-scan-action@v5` using a required `SONAR_TOKEN` secret (passed via `secrets: inherit`).

### 5. Build, Trivy Image Scan, Push (`docker.yml`)
- Logs into DockerHub using `DOCKER_USERNAME` (var) and `DOCKERHUB_TOKEN` (secret).
- Builds the image locally only (`push: false, load: true`) — does not push yet.
- Runs Trivy in `image` mode against the built image with the same CRITICAL/HIGH gate, so a vulnerable image is never pushed.
- Only after the scan passes: `docker push` publishes `<DOCKER_USERNAME>/online-food-delivery-frontend:latest`.

### 6. Deploy to EC2 (`cd.yml`)
- SSHes into EC2 (self-hosted runner, via `appleboy/ssh-action`) using `EC2_HOST`/`EC2_USERNAME`/`EC2_SSH_KEY` secrets.
- On the EC2 host: logs into DockerHub, pulls the new `:latest` image, stops/removes the old container (ignoring errors if absent), runs the new one detached with `--restart unless-stopped` on port `5000`, injecting `APP_SECRET_KEY` as `SECRET_KEY`.
- Prunes Docker images older than 48h.

### 7. DAST Scan (`dast_scan.yml`)
- Runs on the same self-hosted EC2 runner, 15-minute timeout.
- Waits up to 60s for `http://localhost:5000/healthz`; fails the job if the app never becomes healthy (a deployment problem, not a security finding).
- Runs an OWASP ZAP baseline scan (`zaproxy/zaproxy:stable`, host network) against the live app, producing `report.html`/`report.json`. ZAP findings themselves never fail the build (`|| true`) — this stage is report-only for security findings.
- Copies reports back from EC2 via `scp`, then uploads them as a build artifact (`zap-baseline-report`, 14-day retention) using `if: always()`.

## Pipeline Flow Diagram

```mermaid
flowchart TD
    A[Push to master] --> B[Secret-Scanning<br/>Gitleaks]
    B --> C[Trivy-FS-Scan<br/>filesystem/deps]
    C --> D[Code-Linter-and-Test<br/>Ruff + pytest matrix]
    D --> E[Sonar-Scan<br/>SonarCloud]
    E --> F[Docker-Build-and-Push]
    F --> F1[Build image]
    F1 --> F2[Trivy image scan]
    F2 --> F3[Push to DockerHub]
    F3 --> G[Deploy-to-EC2<br/>SSH pull + restart container]
    G --> H[DAST-Scan]
    H --> H1[Wait for /healthz]
    H1 --> H2[ZAP baseline scan]
    H2 --> H3[Upload report]

    style B fill:#f8d7da,stroke:#842029
    style C fill:#f8d7da,stroke:#842029
    style D fill:#f8d7da,stroke:#842029
    style E fill:#f8d7da,stroke:#842029
    style F2 fill:#f8d7da,stroke:#842029
    style H2 fill:#d1e7dd,stroke:#0f5132
```

Red stages are hard gates that can fail and stop the pipeline. The ZAP scan
(green) is report-only; only the preceding health check can fail the DAST
job.
