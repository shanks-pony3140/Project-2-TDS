import os
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, HttpUrl
from dotenv import load_dotenv
from solver.solver import main_solver

# --- Scaffolding for Rate Limiting ---
# To enable rate limiting with Redis:
# 1. Uncomment the following lines.
# 2. Ensure you have a Redis instance running.
# 3. Add the redis URL to your environment variables.
# from slowapi import Limiter, _rate_limit_exceeded_handler
# from slowapi.util import get_remote_address
# from slowapi.errors import RateLimitExceeded
#
# limiter = Limiter(key_func=get_remote_address, default_limits=["5/minute"])

# --- Scaffolding for Sentry ---
# To enable Sentry for error tracking:
# 1. Uncomment the following lines.
# 2. Set the SENTRY_DSN environment variable.
# import sentry_sdk
# sentry_dsn = os.getenv("SENTRY_DSN")
# if sentry_dsn:
#     sentry_sdk.init(dsn=sentry_dsn, traces_sample_rate=1.0)

# Load environment variables from .env file
load_dotenv()

# --- FastAPI App Initialization ---
app = FastAPI(
    title="Quiz Solver API",
    description="An API to solve JavaScript-rendered quizzes using Playwright.",
    version="1.0.0",
)

# Apply the rate limiter to the app
# app.state.limiter = limiter
# app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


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
# @limiter.limit("5/minute") # Uncomment to apply rate limit
async def process_quiz(request: QuizRequest, http_request: Request):
    """
    Accepts a quiz URL, validates the secret, and starts the solving process.
    """
    if request.secret != QUIZ_SECRET:
        raise HTTPException(status_code=403, detail="Invalid secret.")

    try:
        result = await main_solver(str(request.url), request.email, request.secret)
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result)
        return result
    except HTTPException as e:
        raise e
    except Exception as e:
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


# --- Structured Logging ---
# To enable structured JSON logging, configure uvicorn to use a custom logging class.
# This is typically done in a production environment.
# Example command:
# uvicorn main:app --host 0.0.0.0 --port $PORT --log-config logging.json
