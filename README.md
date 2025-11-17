# TDS LLM Quiz Solver

This repository contains a production-ready, containerized API service that solves JavaScript-rendered quizzes. It uses FastAPI for the web server, Playwright for browser automation, and provides a suite of tools for prompt-testing and CI/CD.

## Features

- **Robust Quiz Solver**: A resilient solver that uses multiple Playwright browser engines (Chromium, Firefox, Webkit) and intelligent parsing heuristics.
- **Production-Ready API**: A FastAPI endpoint that is containerized with Docker, configured for CI/CD with GitHub Actions, and ready for deployment.
- **One-Click Deploy**: Includes a `render.yaml` file for easy, one-click deployment to [Render](https://render.com/).
- **Prompt-Testing Harness**: A flexible script to test LLM prompts against various models (OpenAI, Gemini, Claude) and check for "codeword" leaks.
- **Comprehensive Testing**: Includes a full suite of unit and integration tests to ensure reliability.

## Getting Started

### Prerequisites

- Python 3.11+
- Docker
- Git

### Running Locally

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd tds-llm-quiz-solver
    ```

2.  **Set up environment variables:**
    Create a `.env` file by copying the example file:
    ```bash
    cp .env.example .env
    ```
    Fill in the required environment variables in the `.env` file:
    - `QUIZ_SECRET`: A secret string that clients must provide to use the API.
    - `OPENAI_API_KEY` (Optional): Your API key for OpenAI models, used by the prompt-testing harness.

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    playwright install --with-deps
    ```

4.  **Run the application:**
    ```bash
    uvicorn main:app --reload
    ```
    The API will be available at `http://localhost:8000`.

### Running with Docker

1.  **Build the Docker image:**
    ```bash
    docker build -t quiz-solver-api .
    ```

2.  **Run the Docker container:**
    Make sure your `.env` file is populated.
    ```bash
    docker run -p 8000:8000 --env-file .env quiz-solver-api
    ```

## Deployment to Render

This application is optimized for deployment on [Render](https://render.com/) using the provided `render.yaml` blueprint.

### One-Click Deployment:

1.  **Fork this repository to your own GitHub account.**
2.  **Go to the Render Blueprint dashboard:** [https://dashboard.render.com/blueprints](https://dashboard.render.com/blueprints)
3.  **Click "New Blueprint Instance" and connect the fork of this repository.** Render will automatically detect and use the `render.yaml` file.
4.  **Fill in the required environment variables in the Render UI** during the setup process. At a minimum, you must provide a unique `QUIZ_SECRET`.
5.  **Deploy.** Render will handle the rest.

## API Usage

The primary endpoint is `POST /quiz-endpoint`.

**Request Body (JSON):**
```json
{
  "email": "user@example.com",
  "secret": "your_quiz_secret",
  "url": "https://example-quiz-url.com"
}
```

**Example `cURL` Request:**
```bash
curl -X POST "http://localhost:8000/quiz-endpoint" \
-H "Content-Type: application/json" \
-d '{
  "email": "test@example.com",
  "secret": "your_quiz_secret",
  "url": "https://tds-llm-analysis.s-anand.net/demo"
}'
```

## Tools

### Prompt-Testing Harness

The prompt-testing harness (`tools/run_prompt_tests.py`) is a powerful script for evaluating LLM prompts.

**How to run it:**
1.  Ensure your API keys are set in your `.env` file (`OPENAI_API_KEY`, etc.).
2.  Run the script from the root of the repository. Use the `--dry-run` flag to test the script without making real API calls.
    ```bash
    python tools/run_prompt_tests.py
    ```

### Makefile

A `Makefile` is provided with convenient targets:
- `make run`: Runs the FastAPI server locally.
- `make test`: Runs the full `pytest` test suite.
- `make lint`: Lints and formats the code.
- `make build`: Builds the Docker image.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
