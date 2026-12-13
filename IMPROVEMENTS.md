# TalentAI — Local Development Notes

This repository is a student project and local demonstration, not a production-ready recruitment system. Do not process real candidate data or upload personal documents unless you have the necessary consent, security controls, retention rules, and a reviewed deployment.

## Current project scope

- React frontend and FastAPI backend
- PostgreSQL for application records
- Redis for short-lived OTP and progress messages
- RabbitMQ for asynchronous resume-processing jobs
- A worker that supports a mock scoring path for demonstrations
- Optional SMTP and S3 configuration

The local Docker Compose setup runs one worker replica. Mock scoring is not a validated hiring assessment and must not be used to make employment decisions.

## Environment configuration

Copy `.env.example` to `.env`, then replace all `REPLACE_ME` values. Generate secrets locally:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Set:
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB`
- `DATABASE_URL` with the same database username, password, and database name
- `SECRET_KEY` and `ENCRYPTION_KEY`
- `ADMIN_EMAIL` and `ADMIN_PASSWORD` only when you want the app to create the first local admin
- `CORS_ORIGINS` to the exact frontend origins used by your environment
- `RABBITMQ_USER` and a unique `RABBITMQ_PASSWORD` for the broker; do not use the default `guest` account
- SMTP variables if email OTP delivery is required

Never commit `.env`, real credentials, API keys, encryption keys, database dumps, or real candidate résumés.

## Demo mode

- `DEMO_MODE=false` is the default. In this mode, OTP is never returned in the API response or written to logs.
- For a private local demo only, you may temporarily set `DEMO_MODE=true`. If SMTP delivery fails, the OTP is written to the backend log to support local testing.
- The Docker Compose worker uses `MOCK_MODE=true`; its scores are illustrative mock output, not live model judgments.
- Do not expose the local demo services to the public internet.

## Local run

```bash
docker compose up --build
```

The services bind to localhost ports. The app creates the first admin from `ADMIN_EMAIL` and `ADMIN_PASSWORD` if both are provided. There is no public default admin-setup endpoint.

## Known limitations before any real deployment

- No independent security review or penetration test has been performed.
- No fairness, validity, or adverse-impact study has been performed for screening scores.
- No production data-retention, deletion, access-audit, or consent workflow has been verified.
- Configure managed secrets, HTTPS, database backups, least-privilege access, monitoring, and explicit retention policies before any production use.
