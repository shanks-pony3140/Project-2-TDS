# Makefile for tds-llm-quiz-solver

.PHONY: help run test lint build deploy-render

help:
	@echo "Commands:"
	@echo "  run           : Run the FastAPI server locally with uvicorn."
	@echo "  test          : Run the test suite with pytest."
	@echo "  lint          : Run black and flake8 to lint and format the code."
	@echo "  build         : Build the Docker image for the application."
	@echo "  deploy-render : Placeholder for Render deployment (requires RENDER_API_KEY)."

run:
	uvicorn main:app --reload

test:
	PYTHONPATH=. pytest

lint:
	flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	black .

build:
	docker build -t quiz-solver-api .

deploy-render:
ifeq ($(RENDER_API_KEY),)
	@echo "RENDER_API_KEY is not set. Skipping deployment."
else
	@echo "Deploying to Render..."
	# Add your Render deployment command here, e.g., using the Render API.
endif
