"""Response parsing logic for LEGO analysis"""

import re
from typing import Optional
from app.models import LegoAnalysis


def parse_lego_response(raw_response: str) -> Optional[LegoAnalysis]:
    """
    Parse LLaVA response into structured LEGO analysis

    Args:
        raw_response: Raw text response from LLaVA

    Returns:
        LegoAnalysis object or None if parsing fails
    """
    # Define patterns to extract fields
    patterns = {
        "color": r"COLOR:\s*(.+?)(?:\n|$)",
        "type": r"TYPE:\s*(.+?)(?:\n|$)",
        "dimensions": r"DIMENSIONS:\s*(.+?)(?:\n|$)",
        "special_features": r"SPECIAL:\s*(.+?)(?:\n|$)",
        "condition": r"CONDITION:\s*(.+?)(?:\n|$)",
        "era": r"ERA:\s*(.+?)(?:\n|$)",
        "confidence": r"CONFIDENCE:\s*(\d+)%?"
    }

    extracted = {}

    # Extract each field using regex
    for field, pattern in patterns.items():
        match = re.search(pattern, raw_response, re.IGNORECASE | re.MULTILINE)
        if match:
            value = match.group(1).strip()
            # Clean up the value
            value = value.rstrip(".,;:")
            extracted[field] = value

    # Validate we have all required fields
    required_fields = ["color", "type", "dimensions", "special_features", "condition", "era"]
    missing_fields = [f for f in required_fields if f not in extracted]

    if missing_fields:
        # Try fallback parsing for less structured responses
        extracted = fallback_parse(raw_response)
        if not extracted:
            return None

    # Convert confidence to integer
    try:
        if "confidence" in extracted:
            confidence = int(extracted["confidence"])
        else:
            # Default confidence if not specified
            confidence = 50
    except (ValueError, KeyError):
        confidence = 50

    # Ensure confidence is in valid range
    confidence = max(0, min(100, confidence))

    try:
        return LegoAnalysis(
            color=extracted.get("color", "Unknown"),
            type=extracted.get("type", "Unknown"),
            dimensions=extracted.get("dimensions", "Unknown"),
            special_features=extracted.get("special_features", "None"),
            condition=extracted.get("condition", "Unknown"),
            era=extracted.get("era", "Unknown"),
            confidence=confidence
        )
    except Exception:
        return None


def fallback_parse(raw_response: str) -> Optional[dict]:
    """
    Fallback parser for less structured responses

    Args:
        raw_response: Raw text response

    Returns:
        Dictionary of extracted fields or None
    """
    # Try to extract any useful information from free-form text
    extracted = {}

    # Common color patterns
    color_keywords = [
        "red", "blue", "green", "yellow", "black", "white", "gray", "grey",
        "orange", "purple", "brown", "tan", "dark", "light", "bright"
    ]

    # Look for color mentions
    for color in color_keywords:
        if re.search(rf"\b{color}\b", raw_response, re.IGNORECASE):
            extracted["color"] = color.capitalize()
            break

    # Common brick type patterns
    type_keywords = ["brick", "plate", "tile", "slope", "technic", "hinge"]
    for brick_type in type_keywords:
        if re.search(rf"\b{brick_type}\b", raw_response, re.IGNORECASE):
            extracted["type"] = brick_type.capitalize()
            break

    # Look for dimension patterns like "2x4", "1x6", etc.
    dim_match = re.search(r"(\d+)\s*x\s*(\d+)", raw_response, re.IGNORECASE)
    if dim_match:
        extracted["dimensions"] = f"{dim_match.group(1)}x{dim_match.group(2)}"

    # Set defaults for missing fields
    if "color" not in extracted:
        extracted["color"] = "Unknown"
    if "type" not in extracted:
        extracted["type"] = "Unknown"
    if "dimensions" not in extracted:
        extracted["dimensions"] = "Unknown"

    extracted["special_features"] = "None"
    extracted["condition"] = "Unknown"
    extracted["era"] = "Unknown"

    return extracted if extracted else None


def extract_confidence_score(raw_response: str, parsed_analysis: Optional[LegoAnalysis]) -> int:
    """
    Extract or estimate confidence score

    Args:
        raw_response: Raw response text
        parsed_analysis: Parsed analysis object

    Returns:
        Confidence score (0-100)
    """
    if parsed_analysis and parsed_analysis.confidence:
        return parsed_analysis.confidence

    # Look for uncertainty indicators
    uncertainty_patterns = [
        r"\b(unsure|uncertain|unclear|possibly|maybe|might|could be)\b",
        r"\b(hard to tell|difficult to determine)\b",
        r"\?\s*$"
    ]

    confidence = 70  # Default confidence

    for pattern in uncertainty_patterns:
        if re.search(pattern, raw_response, re.IGNORECASE):
            confidence = 40
            break

    # Look for certainty indicators
    certainty_patterns = [
        r"\b(definitely|certainly|clearly|obviously)\b",
        r"\b(this is|appears to be)\b"
    ]

    for pattern in certainty_patterns:
        if re.search(pattern, raw_response, re.IGNORECASE):
            confidence = 85
            break

    return confidence
