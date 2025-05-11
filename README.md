# Dify API Proxy Server

A FastAPI-based proxy server that provides a secure and configurable interface for interacting with the Dify API. This server acts as a middleware between your applications and the Dify API, offering additional features like request logging, error handling, and configurable settings.

## Features

- 🔒 Secure API key management
- 🔄 Support for both streaming and blocking responses
- 📝 Comprehensive request/response logging
- 🌐 CORS support with configurable origins
- ⚡ Async request handling with httpx
- 🏥 Health check endpoint
- ⚙️ Configurable settings via environment variables

## Prerequisites

- Python 3.7+
- Dify API key
- Required Python packages (see Installation)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd <repository-name>
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root with the following variables:
```env
DIFY_API_KEY=your_dify_api_key_here
DIFY_API_BASE_URL=https://api.dify.ai/v1
APP_HOST=0.0.0.0
APP_PORT=8000
LOG_LEVEL=INFO
CORS_ALLOWED_ORIGINS=["*"]
```

## Usage

1. Start the server:
```bash
python afra_server.py
```

2. The server will be available at `http://localhost:8000` (or your configured host/port)

### API Endpoints

#### POST /v1/chat-messages
Main endpoint for chat interactions with Dify.

Request body structure:
```json
{
    "inputs": {},
    "query": "string",
    "response_mode": "streaming|blocking",
    "conversation_id": "string",
    "user": "string",
    "files": [
        {
            "type": "string",
            "transfer_method": "string",
            "url": "string"
        }
    ]
}
```

#### GET /health
Health check endpoint that returns the server status.

## Configuration

The server can be configured through environment variables or a `.env` file. Key configuration options include:

- `DIFY_API_KEY`: Your Dify API key
- `DIFY_API_BASE_URL`: Base URL for Dify API
- `APP_HOST`: Host to run the server on
- `APP_PORT`: Port to run the server on
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `CORS_ALLOWED_ORIGINS`: List of allowed CORS origins

## Error Handling

The server includes comprehensive error handling for:
- Invalid API key configuration
- Dify API errors
- Network connectivity issues
- Invalid request formats

## Development

The project uses:
- FastAPI for the web framework
- Pydantic for data validation
- httpx for async HTTP requests
- uvicorn as the ASGI server

## License

[Add your license information here]

## Contributing

[Add contribution guidelines here] 