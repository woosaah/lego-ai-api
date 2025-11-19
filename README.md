# LEGO Vision API

Python-based REST API that receives LEGO piece images, analyzes them using local Ollama/LLaVA vision model, and returns detailed brick identification data.

## Features

- **Image Analysis**: Upload LEGO piece images and get detailed identification
- **Vision AI**: Powered by Ollama LLaVA running on local hardware
- **Structured Output**: Returns color, type, dimensions, condition, and confidence scores
- **Fast Processing**: <3s response time on RTX 4070
- **Robust**: Automatic retry logic, error handling, and fallback parsing
- **Rate Limiting**: 60 requests/hour per IP for analysis endpoint
- **Production Ready**: Systemd service, validation scripts, and deployment tools
- **API Documentation**: Auto-generated interactive docs at `/docs`

## Quick Start

### Prerequisites

- Python 3.11+
- [Ollama](https://ollama.ai/) installed and running
- LLaVA model pulled: `ollama pull llava`
- RTX 4070 GPU (or compatible) for optimal performance

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd lego-ai-api
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment:
```bash
cp .env.example .env
# Edit .env with your settings
```

5. Start the server:
```bash
python -m app.main
```

The API will be available at `http://localhost:5000`

### Quick Start with Makefile

For convenience, use the included Makefile:

```bash
# Complete setup (install deps, validate, create .env)
make setup

# Validate your configuration
make validate

# Run the server
make run

# Run with auto-reload (development)
make run-dev

# Run tests
make test

# View all available commands
make help
```

## Configuration

Edit `.env` file to configure:

```bash
# API Settings
API_HOST=0.0.0.0
API_PORT=5000
MAX_UPLOAD_SIZE_MB=10

# Ollama Settings
OLLAMA_BASE_URL=http://192.168.1.243:11434
OLLAMA_MODEL=llava
OLLAMA_TIMEOUT=30

# Logging
LOG_LEVEL=INFO
LOG_FILE=lego_vision.log
```

## API Endpoints

### POST `/api/v1/analyze`

Analyze a LEGO piece image.

**Request:**
```bash
curl -X POST "http://localhost:5000/api/v1/analyze" \
  -F "image=@lego_piece.jpg" \
  -F 'options={"include_rebrickable": false}'
```

**Response:**
```json
{
  "success": true,
  "analysis": {
    "color": "Bright Red",
    "type": "Brick",
    "dimensions": "2x4",
    "special_features": "None",
    "condition": "New",
    "era": "Modern",
    "confidence": 92
  },
  "raw_response": "COLOR: Bright Red...",
  "processing_time_ms": 1240,
  "model_used": "llava",
  "analysis_id": "abc123"
}
```

### GET `/api/v1/health`

Check API and Ollama connectivity.

**Response:**
```json
{
  "status": "healthy",
  "ollama_connected": true,
  "ollama_model": "llava",
  "api_version": "1.0.0",
  "training_enabled": false
}
```

### GET `/api/v1/models`

List available Ollama vision models.

**Response:**
```json
{
  "models": ["llava", "llava:13b", "bakllava"],
  "current": "llava"
}
```

## API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:5000/docs`
- ReDoc: `http://localhost:5000/redoc`

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_parsers.py -v

# Test API endpoints (server must be running)
./examples/test_api.sh

# Use Python client example
python examples/client_example.py path/to/lego.jpg
```

See `examples/README.md` for more testing examples and usage.

## Production Deployment

### Systemd Service

Deploy as a system service for automatic startup and restart:

```bash
# Install service (requires sudo)
make deploy-systemd

# Start the service
sudo systemctl start lego-vision-api

# Check status
sudo systemctl status lego-vision-api

# View logs
sudo journalctl -u lego-vision-api -f
```

Or manually:
```bash
# Copy service file
sudo cp lego-vision-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable lego-vision-api
sudo systemctl start lego-vision-api
```

### Docker Deployment

```bash
# Build image
make docker-build

# Start container
make docker-up

# View logs
make docker-logs

# Stop container
make docker-down
```

Or with docker-compose directly:
```bash
docker-compose up -d
docker-compose logs -f
```

### Validation Script

Before deployment, validate your setup:

```bash
python scripts/validate_setup.py
```

This checks:
- Python version (3.11+)
- Required packages
- Environment configuration
- Ollama connectivity
- LLaVA model availability
- Log directory permissions

## Project Structure

```
lego-ai-api/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # FastAPI app & routes (with rate limiting)
│   ├── config.py            # Configuration management
│   ├── models.py            # Pydantic schemas
│   ├── vision.py            # Ollama/LLaVA integration
│   ├── parsers.py           # Response parsing
│   └── utils.py             # Image validation & helpers
├── tests/
│   ├── test_api.py          # API endpoint tests
│   └── test_parsers.py      # Parser tests
├── examples/
│   ├── test_api.sh          # Bash script to test all endpoints
│   ├── client_example.py    # Python client example
│   └── README.md            # Examples documentation
├── scripts/
│   └── validate_setup.py    # Setup validation script
├── .env.example             # Example environment config
├── .gitignore               # Git ignore rules
├── requirements.txt         # Python dependencies
├── pytest.ini               # Pytest configuration
├── Makefile                 # Development commands
├── Dockerfile               # Docker container config
├── docker-compose.yml       # Docker Compose config
├── lego-vision-api.service  # Systemd service file
└── README.md                # This file
```

## Response Format

The API returns structured LEGO piece analysis:

- **color**: Official LEGO color name (e.g., "Bright Red", "Dark Bluish Gray")
- **type**: Brick category (brick, plate, tile, slope, technic, etc.)
- **dimensions**: Stud configuration (e.g., "2x4", "1x6", "2x2 corner")
- **special_features**: Prints, stickers, unique elements
- **condition**: New/used/damaged based on visible wear
- **era**: Modern (2000+) or Classic (pre-2000) based on color palette
- **confidence**: Model's certainty score (0-100%)

## Error Handling

The API handles various error conditions:

- **400**: Invalid image format or size
- **422**: Model failed to analyze (returns raw response)
- **500**: Ollama connection failed
- **503**: Model not loaded (with auto-retry)

## Development

### Running in Development Mode

```bash
# With auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 5000

# Or using the main module
python -m app.main
```

### Code Quality

```bash
# Format code
black app/ tests/

# Lint
flake8 app/ tests/

# Type checking
mypy app/
```

## Troubleshooting

### Ollama Connection Issues

1. Verify Ollama is running:
```bash
curl http://192.168.1.243:11434/api/tags
```

2. Check LLaVA model is available:
```bash
ollama list | grep llava
```

3. Test LLaVA directly:
```bash
ollama run llava "Describe this image" < test.jpg
```

### Image Upload Errors

- Ensure image is valid JPG/PNG/WebP
- Check file size is under MAX_UPLOAD_SIZE_MB (default 10MB)
- Verify image is not corrupted

### Low Confidence Scores

- Use better lighting when photographing LEGO pieces
- Ensure piece is in focus and fills most of the frame
- Try different angles if features aren't clear
- Clean the piece to reveal true color

## Performance

Typical performance on RTX 4070:
- Analysis time: 1-2s per image
- API response: <3s total
- Throughput: ~20 requests/minute
- Memory: <500MB baseline, <2GB under load

## Roadmap

### Phase 2: Training Data Collection
- Training data collection toggle
- Correction endpoint for user feedback
- File system storage for training samples

### Phase 3: Advanced Features
- Rebrickable API integration
- Part number lookup
- Multi-piece detection
- Set membership checking

### Phase 4: Integration
- COLEHUB dashboard integration
- Mobile app support
- Batch processing
- WebSocket for live camera feed

## License

[Your License Here]

## Contributing

[Your Contribution Guidelines Here]

## Support

For issues and questions:
- Check the [troubleshooting section](#troubleshooting)
- Review logs in `lego_vision.log`
- Open an issue on GitHub

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Powered by [Ollama](https://ollama.ai/) and LLaVA
- Image processing with [Pillow](https://python-pillow.org/)
