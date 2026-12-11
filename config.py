import os

OLLAMA_HOST=os.getenv(
    "OLLAMA_HOST",
    "http://localhost:11434"
)

LLM_MODEL= os.getenv(
    "LLM_MODEL",
    "qwen3:0.6b"
)

CONNECT_TIMEOUT =5.0
READ_TIMEOUT = 120.0
TOTAL_TIMEOUT = 180.0

MAX_ATTEMPTS = 3

CONTEXT_SIZE = 4096