import os
import time

from ollama import AsyncClient
from schemas import ChatResponse


class LLMService:
    def __init__(self):
        self.model = os.getenv("LLM_MODEL","qwen3:0.6b")

        self.client = AsyncClient(
            host="http://localhost:11434",
            timeout=120.0
        )

    async def generate(
            self,
            prompt: str,
            temperature: float = 0.3,
            max_tokens: int =200
    ) -> ChatResponse:
        start =time.perf_counter()
        result = await self.client.chat(
            model = self.model,
            messages=[
                {
                    "role":"system",
                    "content":(
                         "You are a helpful assistant. "
                         "Give clear and concise answers. "
                        #  "Acknowledge uncertainty when appropriate."
                         "Classify this customer review as positive, negative or neutral. Return only the label."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
        think = False,
        stream = False,
        options={
            "temperature": temperature,
            "num_predict": max_tokens,
            "num_ctx": 4096
        }
        )

        latency = time.perf_counter() - start

        return ChatResponse(
            response=result.message.content or "",
            model=result.model or self.model,
            input_tokens=result.prompt_eval_count or 0,
            output_tokens=result.eval_count or 0,
            latency_seconds=round(latency,3)
        )

llm_service = LLMService()

