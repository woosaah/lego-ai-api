# LEGO Vision API - Examples

This directory contains example scripts and test utilities for the LEGO Vision API.

## Quick Test

Test all API endpoints with the provided bash script:

```bash
./examples/test_api.sh
```

Set custom API URL:
```bash
API_URL=http://192.168.1.243:5000 ./examples/test_api.sh
```

## Python Client Example

Analyze a LEGO piece image using the Python client:

```bash
python examples/client_example.py path/to/lego_brick.jpg
```

Example output:
```
Checking API health...
✓ API Status: healthy
✓ Ollama Connected: True

Analyzing image: red_brick.jpg

=== LEGO Piece Analysis ===
Color:       Bright Red
Type:        Brick
Dimensions:  2x4
Special:     None
Condition:   New
Era:         Modern
Confidence:  92%

Processing time: 1240ms
Model used: llava
```

## Manual cURL Examples

### Health Check
```bash
curl http://localhost:5000/api/v1/health | jq '.'
```

### List Models
```bash
curl http://localhost:5000/api/v1/models | jq '.'
```

### Analyze Image
```bash
curl -X POST http://localhost:5000/api/v1/analyze \
  -F "image=@my_lego.jpg" \
  -F 'options={"include_rebrickable": false}' | jq '.'
```

### With Rate Limiting Test
```bash
# This should succeed (first request)
curl -X POST http://localhost:5000/api/v1/analyze -F "image=@test.jpg"

# After 60 requests in an hour, you'll get:
# HTTP 429 Too Many Requests
```

## Test Images

To test the analyze endpoint, add LEGO piece photos to this directory:
- Use good lighting
- Ensure piece is in focus
- JPG, PNG, or WebP format
- Under 10MB file size

## Rate Limiting

The API enforces 60 requests per hour per IP address for the `/analyze` endpoint. Other endpoints are not rate limited.

## Integration Example

For integrating into your own applications, see `client_example.py` which demonstrates:
- API connection and health checking
- Error handling
- Image upload
- Response parsing
