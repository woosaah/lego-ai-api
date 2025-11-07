"""Tests for response parsing"""

import pytest
from app.parsers import parse_lego_response, extract_confidence_score, fallback_parse


def test_parse_structured_response():
    """Test parsing a well-structured response"""
    raw_response = """
COLOR: Bright Red
TYPE: Brick
DIMENSIONS: 2x4
SPECIAL: None
CONDITION: New
ERA: Modern
CONFIDENCE: 95%
"""
    analysis = parse_lego_response(raw_response)

    assert analysis is not None
    assert analysis.color == "Bright Red"
    assert analysis.type == "Brick"
    assert analysis.dimensions == "2x4"
    assert analysis.special_features == "None"
    assert analysis.condition == "New"
    assert analysis.era == "Modern"
    assert analysis.confidence == 95


def test_parse_case_insensitive():
    """Test parsing with different cases"""
    raw_response = """
color: Dark Bluish Gray
type: Plate
dimensions: 1x6
special: None visible
condition: Used
era: Modern
confidence: 78%
"""
    analysis = parse_lego_response(raw_response)

    assert analysis is not None
    assert analysis.color == "Dark Bluish Gray"
    assert analysis.type == "Plate"
    assert analysis.dimensions == "1x6"
    assert analysis.confidence == 78


def test_parse_without_confidence():
    """Test parsing when confidence is missing"""
    raw_response = """
COLOR: Medium Azure
TYPE: Tile
DIMENSIONS: 1x1
SPECIAL: Printed design
CONDITION: New
ERA: Modern
"""
    analysis = parse_lego_response(raw_response)

    assert analysis is not None
    assert analysis.confidence == 50  # Default confidence


def test_fallback_parse():
    """Test fallback parsing for unstructured responses"""
    raw_response = "This appears to be a red 2x4 brick in good condition."

    result = fallback_parse(raw_response)

    assert result is not None
    assert "red" in result["color"].lower()
    assert result["dimensions"] == "2x4"
    assert "brick" in result["type"].lower()


def test_extract_confidence_with_uncertainty():
    """Test confidence extraction with uncertainty markers"""
    raw_response = "I'm unsure about this piece, it might be dark gray."

    confidence = extract_confidence_score(raw_response, None)

    assert confidence == 40  # Low confidence due to uncertainty


def test_extract_confidence_with_certainty():
    """Test confidence extraction with certainty markers"""
    raw_response = "This is definitely a Bright Red 2x4 brick."

    confidence = extract_confidence_score(raw_response, None)

    assert confidence == 85  # High confidence due to certainty
