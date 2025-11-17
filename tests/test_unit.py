import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from main import app, QUIZ_SECRET

client = TestClient(app)

# --- Unit Tests for Secret Validation ---


def test_missing_secret_header():
    """Endpoint should return 403 if secret is wrong."""
    response = client.post(
        "/quiz-endpoint",
        json={
            "email": "test@example.com",
            "secret": "wrong-secret",
            "url": "https://example.com",
        },
    )
    assert response.status_code == 403


# --- Unit Tests for JSON Error Handling ---


def test_invalid_json_payload():
    """Endpoint should return 422 for a malformed JSON payload."""
    response = client.post(
        "/quiz-endpoint",
        json={
            "email": "test@example.com",
            # Missing 'secret' and 'url'
        },
    )
    assert response.status_code == 422  # Unprocessable Entity


def test_invalid_url_format():
    """Endpoint should return 422 if the URL is not a valid HttpUrl."""
    response = client.post(
        "/quiz-endpoint",
        json={
            "email": "test@example.com",
            "secret": QUIZ_SECRET,
            "url": "not-a-valid-url",
        },
    )
    assert response.status_code == 422


# --- Unit Tests with Mocked Solver ---


@pytest.mark.asyncio
@patch("main.main_solver", new_callable=AsyncMock)
async def test_successful_solve_mocked(mock_solver):
    """
    Tests the main endpoint with a mocked solver that returns a success payload.
    """
    mock_solver.return_value = {
        "success": True,
        "engine": "mock_chromium",
        "message": "Mocked success.",
        "submitted_data": {},
        "response": {"correct": True},
    }

    response = client.post(
        "/quiz-endpoint",
        json={
            "email": "test@example.com",
            "secret": QUIZ_SECRET,
            "url": "https://example.com",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["engine"] == "mock_chromium"
    mock_solver.assert_called_once()


@pytest.mark.asyncio
@patch("main.main_solver", new_callable=AsyncMock)
async def test_failed_solve_mocked(mock_solver):
    """
    Tests the main endpoint with a mocked solver that returns a failure payload.
    """
    mock_solver.return_value = {
        "success": False,
        "engine": "mock_all_failed",
        "message": "Mocked failure.",
        "submitted_data": None,
        "response": None,
    }

    response = client.post(
        "/quiz-endpoint",
        json={
            "email": "test@example.com",
            "secret": QUIZ_SECRET,
            "url": "https://example.com",
        },
    )

    assert response.status_code == 500
    # The TestClient nests the HTTPExeption detail under a "detail" key.
    data = response.json()
    assert data["detail"]["success"] is False
    assert data["detail"]["message"] == "Mocked failure."
    mock_solver.assert_called_once()
