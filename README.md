# TalentAI — Resume Screener & Talent Intelligence Platform

A student-built prototype that demonstrates a resume-processing workflow with asynchronous jobs, a recruiter dashboard, and illustrative screening results.

> **Project status:** local demonstration / prototype. This repository has not had an independent security review, production readiness review, or fairness validation. Do not use it to make real hiring decisions or process real candidate documents.

## Architecture

\`\`\`mermaid
flowchart LR
  Recruiter[Recruiter] --> UI[React frontend]
  UI --> API[FastAPI backend]
  API --> Queue[RabbitMQ]
  Queue --> Worker[Resume worker]
  Worker --> DB[(PostgreSQL)]
  API <--> Redis[(Redis: OTP and progress)]
  Worker --> Redis
\`\`\`

The API accepts work and queues it; the worker processes queued jobs and persists their state. The current Docker Compose configuration starts one worker replica. Screening scores are mock output and are not a validated hiring model.

## Local setup

### 1. Prepare environment variables

Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

Generate unique values locally:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
python -c "import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"
```

Edit `.env` and replace every `REPLACE_ME` placeholder. Use the first command's output for `SECRET_KEY`, the second for `ENCRYPTION_KEY`, and a separate long random value for `POSTGRES_PASSWORD`. Make sure the password in `DATABASE_URL` exactly matches `POSTGRES_PASSWORD`. Set a separate random value for `RABBITMQ_PASSWORD` and keep `RABBITMQ_USER` as the custom local service account; do not use RabbitMQ's default `guest` account.

Set `ADMIN_EMAIL` and `ADMIN_PASSWORD` if you want the backend to create the first admin account at startup. Use a unique password. Configure SMTP credentials if you want OTP codes delivered by email while `DEMO_MODE=false`. For a private local test only, `DEMO_MODE=true` exposes the OTP in the response/log when SMTP delivery fails. No default admin account or public admin-setup endpoint is provided.

### 2. Start the local services

```powershell
docker compose up --build
```

### 3. Open the local apps

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs
- RabbitMQ management: http://localhost:15672 (sign in with the `RABBITMQ_USER` and `RABBITMQ_PASSWORD` from `.env`)
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001

The local services bind to localhost. Do not expose them publicly.

## Demo behavior

- `DEMO_MODE=false` is the default. OTPs are not returned in the API response or logged.
- For a private local demonstration only, set `DEMO_MODE=true` to expose the OTP for testing if SMTP is unavailable. Never use this setting on a public deployment.
- The worker is configured with `MOCK_MODE=true` in the local Compose file. Its scores are illustrative mock output, not scores from a validated hiring model.
- Set an LLM API key and review the worker configuration before experimenting with live model calls.

## Current capabilities

- Create and manage job descriptions.
- Upload PDF resumes for asynchronous processing.
- Queue work through RabbitMQ and store records in PostgreSQL.
- Display screening status and illustrative scoring information.
- Use OTP-based login for the configured local admin account.

## Important limitations

- No independent security or penetration test has been completed.
- No fairness, validity, or adverse-impact study has been completed for screening scores.
- No verified production data-retention, deletion, or candidate-consent workflow is provided.
- Mock scores must not be used as hiring recommendations or as the sole basis for candidate decisions.
- Before any real deployment, add managed secrets, HTTPS, strict access control, audit logging, data-retention/deletion controls, backups, monitoring, and an independent security review.

## Repository

- Frontend: [frontend/](frontend/)
- Backend: [backend/](backend/)
- Worker: [worker/](worker/)
- Local configuration template: [.env.example](.env.example)
- Development notes: [IMPROVEMENTS.md](IMPROVEMENTS.md)
