import json
import logging

from datetime import datetime, timezone

class JSONFormatter(logging.Formatter):
    def format(self,record):
        data={
            "timestamp": datetime.fromtimestamp(
                record.created,
                tz=timezone.utc
            ).isoformat(),

            "level": record.levelname,
            "logger": record.name,
            "event": record.getMessage()
        }

        for field in [
            "model",
            "attempt",
            "latency_seconds",
            "input_tokens",
            "output_tokens",
            "error",
            "request_id"
        ]:
            if hasattr(record,field):
                data[field]=getattr(
                    record,field
                )
        return json.dumps(data)

def configure_logging():
    logger =logging.getLogger("knowledge_ai")
    logger.setLevel(logging.INFO)
    logger.propagate=False
    handler=logging.StreamHandler()
    handler.setFormatter(JSONFormatter())

    logger.handlers.clear()
    logger.addHandler(handler)