"""Pydantic models for request/response schemas"""

from typing import Optional
from pydantic import BaseModel, Field


class AnalyzeOptions(BaseModel):
    """Options for image analysis"""
    include_rebrickable: bool = Field(default=False, description="Include Rebrickable data")
    multiple_pieces: bool = Field(default=False, description="Multiple pieces in image")
    save_for_training: bool = Field(default=False, description="Save for training data (Phase 2)")
    user_id: Optional[str] = Field(default=None, description="User ID for tracking (Phase 2)")


class LegoAnalysis(BaseModel):
    """LEGO piece analysis result"""
    color: str = Field(..., description="LEGO color name")
    type: str = Field(..., description="Brick type")
    dimensions: str = Field(..., description="Stud configuration")
    special_features: str = Field(..., description="Special features")
    condition: str = Field(..., description="Condition")
    era: str = Field(..., description="Era (Modern/Classic)")
    confidence: int = Field(..., ge=0, le=100, description="Confidence score 0-100")


class AnalyzeResponse(BaseModel):
    """Response from analyze endpoint"""
    success: bool = Field(..., description="Success status")
    analysis: Optional[LegoAnalysis] = Field(None, description="Analysis result")
    raw_response: str = Field(..., description="Raw model response")
    processing_time_ms: int = Field(..., description="Processing time in milliseconds")
    model_used: str = Field(..., description="Model used for analysis")
    analysis_id: Optional[str] = Field(None, description="Analysis ID (Phase 2)")
    saved_for_training: bool = Field(default=False, description="Saved for training (Phase 2)")
    error: Optional[str] = Field(None, description="Error message if failed")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Health status")
    ollama_connected: bool = Field(..., description="Ollama connection status")
    ollama_model: str = Field(..., description="Ollama model name")
    api_version: str = Field(..., description="API version")
    training_enabled: bool = Field(default=False, description="Training data enabled (Phase 2)")


class ModelsResponse(BaseModel):
    """Available models response"""
    models: list[str] = Field(..., description="Available models")
    current: str = Field(..., description="Current model")


class CorrectionData(BaseModel):
    """Correction data for training (Phase 2)"""
    color: Optional[str] = Field(None, description="Corrected color")
    type: Optional[str] = Field(None, description="Corrected type")
    dimensions: Optional[str] = Field(None, description="Corrected dimensions")
    special_features: Optional[str] = Field(None, description="Corrected special features")
    condition: Optional[str] = Field(None, description="Corrected condition")
    era: Optional[str] = Field(None, description="Corrected era")


class CorrectRequest(BaseModel):
    """Request for submitting corrections (Phase 2)"""
    analysis_id: str = Field(..., description="Analysis ID to correct")
    corrections: CorrectionData = Field(..., description="Correction data")
    user_id: str = Field(..., description="User ID submitting correction")


class CorrectResponse(BaseModel):
    """Response from correction endpoint (Phase 2)"""
    success: bool = Field(..., description="Success status")
    training_data_saved: bool = Field(..., description="Training data saved")
    image_saved: bool = Field(..., description="Image saved")
    error: Optional[str] = Field(None, description="Error message if failed")
