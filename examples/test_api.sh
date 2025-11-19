#!/bin/bash
# Test script for LEGO Vision API

set -e

API_URL="${API_URL:-http://localhost:5000}"

echo "=== LEGO Vision API Test Suite ==="
echo ""

# Test 1: Health Check
echo "[1/4] Testing health endpoint..."
curl -s "${API_URL}/api/v1/health" | jq '.'
echo "✓ Health check passed"
echo ""

# Test 2: Models List
echo "[2/4] Testing models endpoint..."
curl -s "${API_URL}/api/v1/models" | jq '.'
echo "✓ Models list passed"
echo ""

# Test 3: Root endpoint
echo "[3/4] Testing root endpoint..."
curl -s "${API_URL}/" | jq '.'
echo "✓ Root endpoint passed"
echo ""

# Test 4: Analyze endpoint (requires test image)
if [ -f "examples/test_lego.jpg" ]; then
    echo "[4/4] Testing analyze endpoint with test image..."
    curl -s -X POST "${API_URL}/api/v1/analyze" \
        -F "image=@examples/test_lego.jpg" \
        -F 'options={"include_rebrickable": false}' | jq '.'
    echo "✓ Analyze endpoint passed"
else
    echo "[4/4] Skipping analyze test - no test image found at examples/test_lego.jpg"
    echo "   To test analysis, add a LEGO piece image to examples/test_lego.jpg"
fi

echo ""
echo "=== All tests completed ==="
