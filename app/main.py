"""Main FastAPI application for LEGO Vision API"""

import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app import __version__
from app.config import settings
from app.models import (
    AnalyzeOptions,
    AnalyzeResponse,
    HealthResponse,
    ModelsResponse,
    LegoAnalysis
)
from app.vision import ollama_client
from app.parsers import parse_lego_response, extract_confidence_score
from app.utils import read_and_validate_image, generate_analysis_id

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(settings.log_file),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events"""
    # Startup
    logger.info("Starting LEGO Vision API...")
    logger.info(f"Ollama URL: {settings.ollama_base_url}")
    logger.info(f"Ollama Model: {settings.ollama_model}")

    # Check Ollama connection
    connected = await ollama_client.check_connection()
    if connected:
        logger.info("✓ Ollama connection successful")
    else:
        logger.warning("✗ Ollama connection failed - API will return errors until Ollama is available")

    yield

    # Shutdown
    logger.info("Shutting down LEGO Vision API...")


# Create FastAPI app
app = FastAPI(
    title="LEGO Vision API",
    description="REST API for analyzing LEGO pieces using Ollama/LLaVA vision model",
    version=__version__,
    lifespan=lifespan
)

# Add rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint"""
    return {
        "message": "LEGO Vision API",
        "version": __version__,
        "docs": "/docs"
    }


@app.get("/api/v1/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint

    Returns API status and Ollama connectivity
    """
    logger.info("Health check requested")

    # Check Ollama connection
    ollama_connected = await ollama_client.check_connection()

    return HealthResponse(
        status="healthy" if ollama_connected else "degraded",
        ollama_connected=ollama_connected,
        ollama_model=settings.ollama_model,
        api_version=__version__,
        training_enabled=settings.enable_training_data
    )


@app.get("/api/v1/models", response_model=ModelsResponse)
async def list_models():
    """
    List available Ollama vision models

    Returns list of available models and current model
    """
    logger.info("Models list requested")

    models = await ollama_client.list_models()

    # Filter for vision models (those containing "llava" or "bakllava")
    vision_models = [m for m in models if "llava" in m.lower()]

    return ModelsResponse(
        models=vision_models if vision_models else models,
        current=settings.ollama_model
    )


@app.post("/api/v1/analyze", response_model=AnalyzeResponse)
@limiter.limit("60/hour")
async def analyze_lego_piece(
    request: Request,
    image: UploadFile = File(..., description="LEGO piece image"),
    options: str = Form(default="{}", description="JSON string of analysis options")
):
    """
    Analyze a LEGO piece image

    Upload an image and receive detailed brick identification data including:
    - Color (official LEGO color name)
    - Type (brick, plate, tile, etc.)
    - Dimensions (stud configuration)
    - Special features
    - Condition
    - Era (Modern/Classic)
    - Confidence score

    Args:
        image: Image file (JPG, PNG, WebP)
        options: JSON string with analysis options

    Returns:
        Detailed LEGO piece analysis
    """
    start_time = time.time()
    analysis_id = generate_analysis_id()

    logger.info(f"Analysis request {analysis_id} started for file: {image.filename}")

    try:
        # Parse options
        import json
        try:
            options_dict = json.loads(options)
            analyze_options = AnalyzeOptions(**options_dict)
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"Invalid options JSON: {e}")
            analyze_options = AnalyzeOptions()

        # Validate and read image
        _, pil_image = await read_and_validate_image(image)
        logger.info(f"Image validated: {pil_image.size} {pil_image.mode}")

        # Check Ollama connection
        if not await ollama_client.check_connection():
            logger.error("Ollama is not accessible")
            raise HTTPException(
                status_code=503,
                detail="Vision model service is unavailable. Please ensure Ollama is running."
            )

        # Analyze with Ollama
        raw_response, success = await ollama_client.analyze_image(pil_image)

        if not success:
            logger.error(f"Ollama analysis failed: {raw_response}")
            processing_time = int((time.time() - start_time) * 1000)
            return AnalyzeResponse(
                success=False,
                analysis=None,
                raw_response=raw_response,
                processing_time_ms=processing_time,
                model_used=settings.ollama_model,
                analysis_id=analysis_id,
                error="Vision model analysis failed"
            )

        # Parse response
        analysis = parse_lego_response(raw_response)

        if not analysis:
            logger.warning("Failed to parse structured response, returning raw response")
            # Create a minimal analysis with extracted confidence
            confidence = extract_confidence_score(raw_response, None)
            analysis = LegoAnalysis(
                color="Unknown",
                type="Unknown",
                dimensions="Unknown",
                special_features="None",
                condition="Unknown",
                era="Unknown",
                confidence=confidence
            )

        processing_time = int((time.time() - start_time) * 1000)
        logger.info(f"Analysis {analysis_id} completed in {processing_time}ms with confidence {analysis.confidence}%")

        return AnalyzeResponse(
            success=True,
            analysis=analysis,
            raw_response=raw_response,
            processing_time_ms=processing_time,
            model_used=settings.ollama_model,
            analysis_id=analysis_id,
            saved_for_training=False  # Phase 2
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in analysis {analysis_id}: {e}", exc_info=True)
        processing_time = int((time.time() - start_time) * 1000)
        return AnalyzeResponse(
            success=False,
            analysis=None,
            raw_response=str(e),
            processing_time_ms=processing_time,
            model_used=settings.ollama_model,
            analysis_id=analysis_id,
            error=f"Internal error: {str(e)}"
        )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    logger.error(f"HTTP {exc.status_code}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "status_code": exc.status_code}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "status_code": 500}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
