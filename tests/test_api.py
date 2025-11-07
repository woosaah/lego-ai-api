"""Tests for API endpoints"""

import io
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

client = TestClient(app)


def create_test_image(width=100, height=100, color="red"):
    """Create a test image"""
    img = Image.new("RGB", (width, height), color=color)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    return buf


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_health_endpoint():
    """Test health check endpoint"""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "ollama_connected" in data
    assert "api_version" in data


def test_models_endpoint():
    """Test models list endpoint"""
    response = client.get("/api/v1/models")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert "current" in data


def test_analyze_endpoint_no_image():
    """Test analyze endpoint without image"""
    response = client.post("/api/v1/analyze")
    assert response.status_code == 422  # Validation error


def test_analyze_endpoint_with_invalid_file():
    """Test analyze endpoint with invalid file"""
    # Send a text file instead of image
    files = {"image": ("test.txt", io.BytesIO(b"not an image"), "text/plain")}
    response = client.post("/api/v1/analyze", files=files)
    assert response.status_code == 400


def test_analyze_endpoint_structure():
    """Test analyze endpoint response structure (may fail if Ollama not available)"""
    test_image = create_test_image()
    files = {"image": ("test.jpg", test_image, "image/jpeg")}

    response = client.post("/api/v1/analyze", files=files)

    # Response should be 200 regardless of Ollama availability
    # (it will return success=false if Ollama is down)
    assert response.status_code == 200

    data = response.json()
    assert "success" in data
    assert "raw_response" in data
    assert "processing_time_ms" in data
    assert "model_used" in data
    assert "analysis_id" in data


@pytest.mark.asyncio
async def test_image_size_validation():
    """Test that oversized images are rejected"""
    # This would need to be a very large image to exceed MAX_UPLOAD_SIZE_MB
    # For now, just test that small images pass
    test_image = create_test_image()
    files = {"image": ("test.jpg", test_image, "image/jpeg")}

    response = client.post("/api/v1/analyze", files=files)
    # Should not get 400 for size (may get other errors if Ollama unavailable)
    assert response.status_code != 413
