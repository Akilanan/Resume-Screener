from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.websockets import WebSocket
from pydantic import BaseModel
from app.api.v1 import auth, jobs, resumes, admin, analytics
from app.core.logging import setup_logging
from app.db.database import engine, Base, SessionLocal
from app.db.models import User, UserRole
from app.core.security import hash_password
from app.core.encryption import encrypt
from app.core.config import settings
import json
import redis
import logging

logger = logging.getLogger(__name__)


def create_initial_admin():
    """Create an admin only when explicit credentials are configured."""
    db = SessionLocal()
    try:
        admin_email = settings.ADMIN_EMAIL.strip()
        admin_password = settings.ADMIN_PASSWORD

        if not admin_email or not admin_password:
            logger.warning("ADMIN_EMAIL/ADMIN_PASSWORD not set; no admin user was created.")
            return

        user = db.query(User).filter(User.email == admin_email).first()
        if user:
            logger.info("Configured admin user already exists.")
            return

        admin = User(
            email=admin_email,
            name_encrypted=encrypt("Admin User"),
            hashed_password=hash_password(admin_password),
            role=UserRole.admin,
            is_active=True,
        )
        db.add(admin)
        db.commit()
        logger.info("Initial admin user created from environment configuration.")
    except Exception:
        db.rollback()
        logger.exception("Error creating initial admin user")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    Base.metadata.create_all(bind=engine)

    # Setup Redis for WebSocket updates
    app.state.redis = redis.Redis(
        host=settings.REDIS_HOST,
        port=6379,
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
    )

    create_initial_admin()
    yield


app = FastAPI(
    title="TalentAI API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Use an explicit allow-list. Never fall back to a wildcard origin.
allowed_origins = [
    origin.strip()
    for origin in settings.CORS_ORIGINS.split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    import time
    import uuid

    request_id = str(uuid.uuid4())[:8]
    request.state.request_id = request_id
    start_time = time.time()
    try:
        response = await call_next(request)
    except Exception as exc:
        logger.error(
            "[%s] Error processing %s %s: %s",
            request_id,
            request.method,
            request.url.path,
            str(exc),
        )
        raise
    process_time = time.time() - start_time
    logger.debug(
        "[%s] %s %s - %s - %.3fs",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        process_time,
    )
    response.headers["X-Request-ID"] = request_id
    return response


# Global exception handler
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled exception: %s", str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


# API routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(jobs.router, prefix="/api/v1/jobs", tags=["Jobs"])
app.include_router(resumes.router, prefix="/api/v1/resumes", tags=["Resumes"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])


@app.get("/")
def root():
    return {"message": "TalentAI API", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "ok"}


class ScreeningProgressRequest(BaseModel):
    job_id: str
    resume_id: str
    status: str
    score: float | None = None
    error: str | None = None


@app.post("/api/v1/screening/progress")
async def update_screening_progress(request: ScreeningProgressRequest):
    """Called by the worker to publish screening progress."""
    try:
        redis_client = app.state.redis
        channel = f"screening:{request.job_id}"
        data = {
            "status": request.status,
            "resume_id": request.resume_id,
            "score": request.score,
            "error": request.error,
        }
        redis_client.publish(channel, json.dumps(data))
        return {"status": "ok"}
    except Exception as exc:
        logger.error("Error publishing screening progress: %s", exc)
        return {"status": "error", "message": "Unable to publish progress"}
