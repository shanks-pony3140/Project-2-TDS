# Use a slim Python base image
FROM python:3.11-slim

# Set environment variables for Render compatibility
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

# Set the working directory
WORKDIR /app

# Copy dependency files
COPY requirements.txt .

# Install dependencies, including the specified Playwright browser
RUN pip install --no-cache-dir -r requirements.txt && \
    playwright install --with-deps chromium

# Copy the rest of the application code
COPY . .

# Expose the port the app runs on
EXPOSE $PORT

# Set the command to run the application, using the PORT env var
# Use the "shell" form of CMD to allow for environment variable expansion
CMD uvicorn main:app --host 0.0.0.0 --port $PORT
