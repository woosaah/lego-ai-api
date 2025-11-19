#!/usr/bin/env python3
"""
Example Python client for LEGO Vision API

Usage:
    python client_example.py path/to/lego_image.jpg
"""

import sys
import httpx
from pathlib import Path


class LegoVisionClient:
    """Simple client for LEGO Vision API"""

    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.client = httpx.Client(timeout=30.0)

    def health_check(self) -> dict:
        """Check API health"""
        response = self.client.get(f"{self.base_url}/api/v1/health")
        response.raise_for_status()
        return response.json()

    def list_models(self) -> dict:
        """List available models"""
        response = self.client.get(f"{self.base_url}/api/v1/models")
        response.raise_for_status()
        return response.json()

    def analyze_image(self, image_path: str, options: dict = None) -> dict:
        """
        Analyze a LEGO piece image

        Args:
            image_path: Path to image file
            options: Optional analysis options

        Returns:
            Analysis result dictionary
        """
        if options is None:
            options = {}

        with open(image_path, "rb") as f:
            files = {"image": (Path(image_path).name, f, "image/jpeg")}
            data = {"options": str(options).replace("'", '"')}

            response = self.client.post(
                f"{self.base_url}/api/v1/analyze",
                files=files,
                data=data
            )
            response.raise_for_status()
            return response.json()

    def close(self):
        """Close the client"""
        self.client.close()


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage: python client_example.py <image_path>")
        print("\nExample:")
        print("  python client_example.py my_lego_brick.jpg")
        sys.exit(1)

    image_path = sys.argv[1]

    if not Path(image_path).exists():
        print(f"Error: Image file not found: {image_path}")
        sys.exit(1)

    # Create client
    client = LegoVisionClient()

    try:
        # Check health
        print("Checking API health...")
        health = client.health_check()
        print(f"✓ API Status: {health['status']}")
        print(f"✓ Ollama Connected: {health['ollama_connected']}")
        print()

        # Analyze image
        print(f"Analyzing image: {image_path}")
        result = client.analyze_image(image_path)

        if result["success"]:
            analysis = result["analysis"]
            print("\n=== LEGO Piece Analysis ===")
            print(f"Color:       {analysis['color']}")
            print(f"Type:        {analysis['type']}")
            print(f"Dimensions:  {analysis['dimensions']}")
            print(f"Special:     {analysis['special_features']}")
            print(f"Condition:   {analysis['condition']}")
            print(f"Era:         {analysis['era']}")
            print(f"Confidence:  {analysis['confidence']}%")
            print(f"\nProcessing time: {result['processing_time_ms']}ms")
            print(f"Model used: {result['model_used']}")
        else:
            print(f"✗ Analysis failed: {result.get('error', 'Unknown error')}")
            print(f"Raw response: {result['raw_response'][:200]}...")

    except httpx.HTTPError as e:
        print(f"✗ API request failed: {e}")
        sys.exit(1)
    finally:
        client.close()


if __name__ == "__main__":
    main()
