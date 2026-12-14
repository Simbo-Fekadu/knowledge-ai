# KnowledgeAI

A local-first AI engineering project for reliable language model integration, structured information extraction and systematic AI evaluation.

## Features

- FastAPI backend with validated request and response schemas.
- Local language model inference using Ollama.
- Real-time NDJSON response streaming.
- Structured invoice extraction using JSON Schema.
- Deterministic financial validation.
- Automatic retries, timeouts and structured logging.
- Versioned extraction prompts.
- Automated model evaluation and comparison.

## Technology Stack

Python, FastAPI, Pydantic, Ollama, Qwen3, uv, Tenacity and pytest.

## Getting Started

1. Install Python, uv and Ollama.
2. Clone the repository.
3. Run `uv sync`.
4. Download the supported model with `ollama pull qwen3:0.6b`.
5. Start Ollama if it is not already running.
6. Start the API with `uv run fastapi dev main.py`.
7. Open `http://localhost:8000/docs`.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Application health |
| POST | /chat | LLM-generated response |
| POST | /chat/stream | Streaming generation |
| POST | /invoices/extract | Structured invoice extraction |

## Testing

Run `uv run python -m pytest -v`.

## Evaluation

See the reports directory for reproducible model benchmarks, extraction accuracy, latency and error analysis.

## Architecture

Document the API layer, inference service, reliability layer, prompt registry and evaluation pipeline.

## Known Limitations

This is a local-development prototype evaluated on synthetic documents. Extracted financial information requires human verification. Authentication, multi-tenant authorization and production deployment are future milestones.

## Roadmap

Document ingestion, chunking, embeddings, semantic retrieval, RAG, citations and advanced evaluation.