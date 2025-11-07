"""Ollama/LLaVA integration for LEGO vision analysis"""

import base64
import logging
from typing import Optional, Tuple
import httpx
from PIL import Image

from app.config import settings
from app.utils import image_to_bytes

logger = logging.getLogger(__name__)


class OllamaClient:
    """Client for interacting with Ollama API"""

    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        self.timeout = settings.ollama_timeout
        self.max_retries = settings.ollama_max_retries

    async def check_connection(self) -> bool:
        """
        Check if Ollama is accessible

        Returns:
            True if connected, False otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama connection check failed: {e}")
            return False

    async def list_models(self) -> list[str]:
        """
        List available Ollama models

        Returns:
            List of model names
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                if response.status_code == 200:
                    data = response.json()
                    return [model["name"] for model in data.get("models", [])]
        except Exception as e:
            logger.error(f"Failed to list models: {e}")

        return []

    async def analyze_image(
        self,
        image: Image.Image,
        prompt: Optional[str] = None
    ) -> Tuple[str, bool]:
        """
        Analyze LEGO image using Ollama LLaVA

        Args:
            image: PIL Image object
            prompt: Optional custom prompt (uses default if not provided)

        Returns:
            Tuple of (response_text, success)
        """
        # Convert image to base64
        image_bytes = image_to_bytes(image, format="JPEG")
        image_b64 = base64.b64encode(image_bytes).decode("utf-8")

        # Use default prompt if not provided
        if not prompt:
            prompt = "Analyze this LEGO piece in detail. Focus on exact color matching to official LEGO color palette."

        # Construct request
        request_data = {
            "model": self.model,
            "prompt": f"{settings.vision_system_prompt}\n\n{prompt}",
            "images": [image_b64],
            "stream": False,
            "options": {
                "temperature": settings.vision_temperature,
                "num_predict": settings.vision_max_tokens
            }
        }

        # Try with retries
        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    logger.info(f"Sending request to Ollama (attempt {attempt + 1}/{self.max_retries})")
                    response = await client.post(
                        f"{self.base_url}/api/generate",
                        json=request_data
                    )

                    if response.status_code == 200:
                        data = response.json()
                        response_text = data.get("response", "")
                        logger.info(f"Received response from Ollama: {len(response_text)} chars")
                        return response_text, True

                    elif response.status_code == 404:
                        # Model not found
                        logger.error(f"Model '{self.model}' not found")
                        return f"Model '{self.model}' not found. Please pull it first with: ollama pull {self.model}", False

                    else:
                        logger.error(f"Ollama request failed with status {response.status_code}: {response.text}")

            except httpx.TimeoutException:
                logger.warning(f"Ollama request timeout (attempt {attempt + 1}/{self.max_retries})")
                if attempt == self.max_retries - 1:
                    return "Request timeout - model may be overloaded", False

            except Exception as e:
                logger.error(f"Ollama request failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt == self.max_retries - 1:
                    return f"Failed to connect to Ollama: {str(e)}", False

        return "Max retries exceeded", False


# Global client instance
ollama_client = OllamaClient()
