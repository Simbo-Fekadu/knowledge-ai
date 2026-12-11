import logging

from logging_config import configure_logging

configure_logging()

logger = logging.getLogger("knowledge_ai")

logger.info(
    "model_initialized",
    extra={
        "model": "qwen3:0.6b"
    }
)