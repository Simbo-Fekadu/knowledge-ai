
import asyncio

from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from services.llm_service import LLMService


def test_generate():

    service = LLMService()

    model_result = SimpleNamespace(
        message=SimpleNamespace(content="Hello!"),
        model="test-model",
        prompt_eval_count=10,
        eval_count=3
    )

    with patch.object(
        service.client,
        "chat",
        new_callable=AsyncMock
    ) as mock_chat:

        mock_chat.return_value = model_result

        result = asyncio.run(
            service.generate("Say hello.")
        )

        assert result.response == "Hello!"
        assert result.input_tokens == 10
        assert result.output_tokens == 3
        assert result.latency_seconds >= 0
