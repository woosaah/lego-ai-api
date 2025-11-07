"""Configuration management for LEGO Vision API"""

import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # API Settings
    api_host: str = Field(default="0.0.0.0", description="API host")
    api_port: int = Field(default=5000, description="API port")
    max_upload_size_mb: int = Field(default=10, description="Max upload size in MB")
    allowed_extensions: str = Field(default="jpg,jpeg,png,webp", description="Allowed file extensions")

    # Ollama Settings
    ollama_base_url: str = Field(default="http://192.168.1.243:11434", description="Ollama base URL")
    ollama_model: str = Field(default="llava", description="Ollama model name")
    ollama_timeout: int = Field(default=30, description="Ollama request timeout in seconds")
    ollama_max_retries: int = Field(default=3, description="Max retries for Ollama requests")

    # Vision Prompt Engineering
    vision_system_prompt: str = Field(
        default="""You are an expert LEGO brick identifier. Analyze the provided image and extract:

1. COLOR: Official LEGO color name (e.g., Bright Red, Dark Bluish Gray, Medium Azure)
2. TYPE: Brick category (brick, plate, tile, slope, technic pin, hinge, etc.)
3. DIMENSIONS: Stud configuration (2x4, 1x6, 2x2 corner, etc.)
4. SPECIAL: Any prints, stickers, transparent elements, or unique features
5. CONDITION: New/used/scratched/damaged based on visible wear
6. ERA: Modern (2000+) or Classic (pre-2000) based on color accuracy

Return ONLY structured data. Be precise with color names. If unsure, state confidence level.
Format your response as:
COLOR: [color name]
TYPE: [brick type]
DIMENSIONS: [stud configuration]
SPECIAL: [special features or "None"]
CONDITION: [condition]
ERA: [Modern/Classic]
CONFIDENCE: [0-100]%""",
        description="System prompt for vision model"
    )
    vision_temperature: float = Field(default=0.2, description="Vision model temperature")
    vision_max_tokens: int = Field(default=500, description="Max tokens for vision model")

    # Future: Rebrickable
    rebrickable_api_key: str = Field(default="", description="Rebrickable API key")
    rebrickable_base_url: str = Field(
        default="https://rebrickable.com/api/v3",
        description="Rebrickable base URL"
    )

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: str = Field(default="lego_vision.log", description="Log file path")

    # Training Data Collection (Optional - Phase 2)
    enable_training_data: bool = Field(default=False, description="Enable training data collection")
    training_data_path: str = Field(
        default="/home/stuart/lego-training",
        description="Training data path"
    )
    auto_save_low_confidence: bool = Field(
        default=False,
        description="Auto-save low confidence predictions"
    )
    auto_save_corrections: bool = Field(
        default=True,
        description="Auto-save user corrections"
    )
    max_training_images: int = Field(default=10000, description="Max training images")
    training_image_format: str = Field(default="jpg", description="Training image format")
    training_image_quality: int = Field(default=85, description="Training image quality")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    @property
    def allowed_extensions_list(self) -> List[str]:
        """Get list of allowed file extensions"""
        return [ext.strip().lower() for ext in self.allowed_extensions.split(",")]

    @property
    def max_upload_size_bytes(self) -> int:
        """Get max upload size in bytes"""
        return self.max_upload_size_mb * 1024 * 1024


# Global settings instance
settings = Settings()
