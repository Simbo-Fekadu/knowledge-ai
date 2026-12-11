
import asyncio
import logging
import time

import httpx

from ollama import AsyncClient, ResponseError

from tenacity import (
    AsyncRetrying,
    stop_after_attempt,
    wait_random_exponential,
    retry_if_exception
)

from config import (
    OLLAMA_HOST,
    LLM_MODEL,
    CONNECT_TIMEOUT,
    READ_TIMEOUT,
    TOTAL_TIMEOUT,
    MAX_ATTEMPTS,
    CONTEXT_SIZE
)

from exceptions import (
    LLMUnavailableError,
    LLMTimeoutError,
    LLMResponseError
)

from schemas import ChatResponse
import json
from contextlib import aclosing
from collections.abc import AsyncIterator

logger = logging.getLogger("knowledge_ai.llm")


def is_retryable(error):

    if isinstance(
        error,
        (
            ConnectionError,
            httpx.ConnectError,
            httpx.ConnectTimeout
        )
    ):
        return True

    if isinstance(error, ResponseError):

        return error.status_code in {
            502, 503, 504
        }

    return False


def log_retry(retry_state):

    error = retry_state.outcome.exception()

    logger.warning(
        "llm_retry",
        extra={
            "attempt": retry_state.attempt_number,
            "error": type(error).__name__
        }
    )

class LLMService:

    def __init__(self):

        self.model = LLM_MODEL

        self.client = AsyncClient(
            host=OLLAMA_HOST,
            timeout=httpx.Timeout(
                READ_TIMEOUT,
                connect=CONNECT_TIMEOUT,
                write=10.0,
                pool=5.0
            )
        )

    async def _request(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int
    ):

        async for attempt in AsyncRetrying(
            stop=stop_after_attempt(
                MAX_ATTEMPTS
            ),

            wait=wait_random_exponential(
                multiplier=1,
                max=8
            ),

            retry=retry_if_exception(
                is_retryable
            ),

            before_sleep=log_retry,

            reraise=True
        ):

            with attempt:

                return await self.client.chat(
                    model=self.model,

                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are a helpful assistant. "
                                "Give concise answers."
                            )
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],

                    think=False,
                    stream=False,

                    options={
                        "temperature": temperature,
                        "num_predict": max_tokens,
                        "num_ctx": CONTEXT_SIZE
                    }
                )

    async def generate(
        self,
        prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 200
    ) -> ChatResponse:

        start = time.perf_counter()

        try:

            async with asyncio.timeout(
                TOTAL_TIMEOUT
            ):

                result = await self._request(
                    prompt,
                    temperature,
                    max_tokens
                )

            content = result.message.content

            if not content:
                raise LLMResponseError(
                    "Model returned an empty response"
                )

            latency = round(
                time.perf_counter() - start,
                3
            )

            response = ChatResponse(
                response=content,
                model=result.model or self.model,
                input_tokens=result.prompt_eval_count or 0,
                output_tokens=result.eval_count or 0,
                latency_seconds=latency
            )

            logger.info(
                "llm_request_completed",
                extra={
                    "model": response.model,
                    "latency_seconds": latency,
                    "input_tokens": response.input_tokens,
                    "output_tokens": response.output_tokens
                }
            )

            return response

        except (
            TimeoutError,
            httpx.TimeoutException
        ) as error:

            logger.error(
                "llm_timeout",
                extra={
                    "error": type(error).__name__
                }
            )

            raise LLMTimeoutError(
                "Model response timed out"
            ) from error

        except (
            ConnectionError,
            httpx.ConnectError
        ) as error:

            logger.error(
                "llm_unavailable",
                extra={
                    "error": type(error).__name__
                }
            )

            raise LLMUnavailableError(
                "Model server unavailable"
            ) from error

        except (
            ResponseError,
            httpx.RequestError
        ) as error:

            logger.error(
                "llm_provider_error",
                extra={
                    "error": type(error).__name__
                }
            )

            raise LLMResponseError(
                "Model request failed"
            ) from error


    async def stream(
        self,
        prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 200) -> AsyncIterator[str]:

        start = time.perf_counter()
        first_token_time = None

        try:

            async with asyncio.timeout(
                TOTAL_TIMEOUT
            ):

                response = await self.client.chat(
                    model=self.model,

                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],

                    stream=True,
                    think=False,

                    options={
                        "temperature": temperature,
                        "num_predict": max_tokens,
                        "num_ctx": CONTEXT_SIZE
                    }
                )

                completed = False

                async with aclosing(response) as chunks:

                    async for chunk in chunks:

                        content = (
                            chunk.message.content or ""
                        )

                        if content:

                            if first_token_time is None:

                                first_token_time = round(
                                    time.perf_counter() - start,
                                    3
                                )

                            yield json.dumps({
                                "type": "token",
                                "content": content
                            }) + "\n"

                        if chunk.done:

                            latency = round(
                                time.perf_counter() - start,
                                3
                            )

                            yield json.dumps({
                                "type": "done",

                                "model": self.model,

                                "input_tokens":
                                    chunk.prompt_eval_count or 0,

                                "output_tokens":
                                    chunk.eval_count or 0,

                                "latency_seconds": latency,

                                "time_to_first_token":
                                    first_token_time
                            }) + "\n"

                            completed = True

                            break

                if not completed:

                    yield json.dumps({
                        "type": "error",
                        "message": "Incomplete model response"
                    }) + "\n"

        except asyncio.CancelledError:

            logger.info("llm_stream_cancelled")

            raise

        except (
            TimeoutError,
            httpx.TimeoutException
        ):

            logger.warning("llm_stream_timeout")

            yield json.dumps({
                "type": "error",
                "message": "Stream timed out"
            }) + "\n"

        except (
            ConnectionError,
            httpx.RequestError,
            ResponseError
        ):

            logger.error("llm_stream_failed")

            yield json.dumps({
                "type": "error",
                "message": "Model stream interrupted"
            }) + "\n"


llm_service = LLMService()
