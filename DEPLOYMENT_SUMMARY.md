# TalentAI — Project and Demo Status

## What this repository contains

TalentAI is a student-built resume-screening prototype. The repository includes a React frontend, a FastAPI backend, PostgreSQL persistence, Redis-backed OTP/progress messaging, RabbitMQ job queuing, and a worker that can demonstrate mock resume scoring.

## What the local demo demonstrates

- Creating job descriptions and uploading test PDF résumés.
- Queuing processing tasks through RabbitMQ.
- Returning illustrative screening results through the dashboard.
- OTP-based login flow for the configured local admin.
- Docker Compose orchestration of the local services.

The local Compose file runs a single worker replica and enables mock scoring. Therefore, the displayed scores are demo output; they are not evidence of a validated model, production throughput, or fair employment assessment.

## Local setup and access

1. Copy `.env.example` to `.env`.
2. Replace all placeholder values. Generate `SECRET_KEY` with `python -c "import secrets; print(secrets.token_urlsafe(48))"` and `ENCRYPTION_KEY` with `python -c "import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"`; use a separate long random database and RabbitMQ password.
3. Set `ADMIN_EMAIL` and `ADMIN_PASSWORD` to create the first local admin. Configure SMTP credentials to receive OTP codes while `DEMO_MODE=false`; use `DEMO_MODE=true` only for a private local demo.
4. Keep `DEMO_MODE=false` by default. Enable it only for a private local demo if you need the OTP exposed for testing.
5. Start with:

```bash
docker compose up --build
```

Local endpoints:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001
- RabbitMQ management: http://localhost:15672

No default username or password is published in this repository.

## Security and responsible-use limits

This project has not undergone an independent security review or production readiness assessment. Do not deploy it publicly or process real candidate data without consent, a privacy and retention plan, least-privilege access, managed secrets, HTTPS, database backups, monitoring, and a professional security review. Screening scores must not be used as the sole basis for employment decisions.

## Verification status

The repository includes manual smoke-test scripts. The documentation does not claim that automated CI, load testing, penetration testing, fairness validation, or production deployment has been completed.
