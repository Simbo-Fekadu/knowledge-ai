import asyncio
import json

from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
import pytest
from ollama import ResponseError
from exceptions import (
    LLMUnavailableError,
    LLMTimeoutError,
    LLMResponseError
)

from services.llm_service import LLMService


def fake_response():
    return SimpleNamespace(
        message=SimpleNamespace(
            content="Hello!"
        ),

        model="test-model",
        prompt_eval_count = 10,
        eval_count =3
    )

@pytest.mark.asyncio
async def test_retry_then_success():
    service = LLMService()

    service.client.chat = AsyncMock(
        side_effect=[
            ConnectionError(),
            fake_response()
        ]
    )

    response = await service.generate("Hello")

    assert response.response == "Hello!"

    assert service.client.chat.await_count == 2


@pytest.mark.asyncio
async def test_retry_exhausted():
    service = LLMService()
    service.client.chat = AsyncMock(
        side_effect = ConnectionError()
    )
    with pytest.raises(LLMUnavailableError):
        await service.generate("Hello")
    assert service.client.chat.await_count == 3


@pytest.mark.asyncio
async def test_permanent_failure_not_retried():
    service = LLMService()
    service.client.chat = AsyncMock(
        side_effect = ResponseError(
            "Model not found",
            404
        )
    )

    with pytest.raises(LLMResponseError):
        await service.generate("Hello")
    assert service.client.chat.await_count == 1


@pytest.mark.asyncio
async def test_overall_timeout():
    service = LLMService()
    async def slow_response(*args, **kwargs):
        await asyncio.sleep(2)
        return fake_response()
    service.client.chat = AsyncMock(
        side_effect = slow_response
    )
    with patch(
        "services.llm_service.TOTAL_TIMEOUT",
        0.05
    ):
        with pytest.raises(LLMTimeoutError):
            await service.generate("Hello")


@pytest.mark.asyncio
async def test_stream_success():
    service = LLMService()
    async def fake_stream():
        yield SimpleNamespace(
            message = SimpleNamespace(
                content="Hello"
            ),
            done =False
        )

        yield SimpleNamespace(
            message =SimpleNamespace(
                content= "!"
            ),
            done=True,
            prompt_eval_count=10,
            eval_count=2
        )
    service.client.chat =AsyncMock(
        return_value = fake_stream()
    )
    events=[]
    async for line in service.stream("Hello"):
        events.append(json.loads(line))
    assert events[0]["type"] == "token"
    assert events[0]["content"] == "Hello"
    assert events[-1]["type"] == "done"



@pytest.mark.asyncio
async def test_stream_failure():

    service = LLMService()

    async def broken_stream():

        yield SimpleNamespace(
            message=SimpleNamespace(
                content="Partial response"
            ),
            done=False
        )

        raise ConnectionError()

    service.client.chat = AsyncMock(
        return_value=broken_stream()
    )

    events = []

    async for line in service.stream("Hello"):

        events.append(json.loads(line))

    assert events[0]["type"] == "token"
    assert events[-1]["type"] == "error"

    assert service.client.chat.await_count == 1
