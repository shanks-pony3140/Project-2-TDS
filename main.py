import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl
from dotenv import load_dotenv
from solver.solver import main_solver

# Load environment variables from .env file
load_dotenv()

# --- FastAPI App Initialization ---
app = FastAPI(
    title="Quiz Solver API",
    description="An API to solve JavaScript-rendered quizzes using Playwright.",
    version="1.0.0",
)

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
async def process_quiz(request: QuizRequest):
    """
    Accepts a quiz URL, validates the secret, and starts the solving process.
    """
    if request.secret != QUIZ_SECRET:
        raise HTTPException(status_code=403, detail="Invalid secret.")

    try:
        result = await main_solver(str(request.url), request.email, request.secret)
        if not result.get("success"):
            # Re-raise the specific HTTPException to preserve the detail
            raise HTTPException(status_code=500, detail=result)
        return result
    except HTTPException as e:
        # If it's already an HTTPException, re-raise it to preserve the payload
        raise e
    except Exception as e:
        # For any other unexpected errors, return a generic structured error
        return HTTPException(status_code=500, detail={"success": False, "message": str(e), "engine": "error"})

@app.get("/", response_model=dict)
def read_root():
    """A simple health check endpoint."""
    return {"status": "ok", "message": "Welcome to the Quiz Solver API!"}

# --- Uvicorn Runner ---
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
