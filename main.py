import os
import asyncio
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, HttpUrl
from dotenv import load_dotenv
from solver.solver import main_solver
import logging
from pythonjsonlogger import jsonlogger

# --- Scaffolding for Rate Limiting ---
# To enable rate limiting:
# 1. Set the RATE_LIMIT_ENABLED environment variable to "true".
# 2. Optionally, provide a REDIS_URL for a distributed limiter.
RATE_LIMIT_ENABLED = os.getenv("RATE_LIMIT_ENABLED", "false").lower() == "true"
limiter = None
if RATE_LIMIT_ENABLED:
    from slowapi import Limiter, _rate_limit_exceeded_handler
    from slowapi.util import get_remote_address
    from slowapi.errors import RateLimitExceeded

    # Use Redis if available, otherwise fall back to an in-process limiter
    redis_url = os.getenv("REDIS_URL")
    if redis_url:
        limiter = Limiter(key_func=get_remote_address, storage_uri=redis_url)
    else:
        # In-process semaphore-based limiter as a fallback
        limiter = Limiter(key_func=get_remote_address, default_limits=["5/minute"])


# --- Scaffolding for Sentry ---
# To enable Sentry for error tracking:
# 1. Set the SENTRY_DSN environment variable.
sentry_dsn = os.getenv("SENTRY_DSN")
if sentry_dsn:
    import sentry_sdk

    sentry_sdk.init(dsn=sentry_dsn, traces_sample_rate=1.0)


# --- Structured Logging ---
logger = logging.getLogger("quiz_solver")
logger.setLevel(logging.INFO)
logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
logHandler.setFormatter(formatter)
logger.addHandler(logHandler)


# Load environment variables from .env file
load_dotenv()

# --- FastAPI App Initialization ---
app = FastAPI(
    title="Quiz Solver API",
    description="An API to solve JavaScript-rendered quizzes using Playwright.",
    version="1.0.0",
)

if limiter:
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# --- Pydantic Models ---
class QuizRequest(BaseModel):
    email: str
    secret: str
    url: HttpUrl


class QuizResponse(BaseModel):
    success: bool
    message: str
    submitted_data: dict | None = None
    response: dict | None = None
    engine: str | None = None


# --- Secret Management ---
QUIZ_SECRET = os.getenv("QUIZ_SECRET")
if not QUIZ_SECRET:
    raise RuntimeError("QUIZ_SECRET environment variable not set.")


# --- API Endpoints ---
@app.post("/quiz-endpoint", response_model=QuizResponse)
async def process_quiz(request: QuizRequest, http_request: Request):
    """
    Accepts a quiz URL, validates the secret, and starts the solving process.
    """
    logger.info(
        "Received quiz request", extra={"url": str(request.url), "email": request.email}
    )

    if limiter:
        await limiter.limit("5/minute")(http_request)

    if request.secret != QUIZ_SECRET:
        raise HTTPException(status_code=403, detail="Invalid secret.")

    try:
        result = await main_solver(str(request.url), request.email, request.secret)
        logger.info("Solver finished", extra={"result": result})
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result)
        return result
    except HTTPException as e:
        logger.error("HTTPException in solver", extra={"detail": e.detail})
        raise e
    except Exception as e:
        logger.error("Unhandled exception in solver", extra={"error": str(e)})
        raise HTTPException(
            status_code=500,
            detail={"success": False, "message": str(e), "engine": "error"},
        )


@app.get("/health", status_code=200)
def health_check():
    """A simple health check endpoint for Render."""
    return {"status": "ok"}


@app.get("/", response_model=dict)
def read_root():
    """A simple health check endpoint."""
    return {"status": "ok", "message": "Welcome to the Quiz Solver API!"}


@app.get("/metrics", response_model=dict)
def get_metrics():
    """A simple placeholder for application metrics."""
    # In a production system, this would return Prometheus-compatible metrics.
    return {"status": "ok", "info": "This is a placeholder for application metrics."}
