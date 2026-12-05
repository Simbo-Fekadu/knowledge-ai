import httpx
from fastapi import FastAPI, HTTPException
from ollama import ResponseError

from schemas import ChatRequest, ChatResponse
from services.llm_service import llm_service


app = FastAPI(
    title="KnowledgeAI",
    version = "0.2.0"
)

@app.get("/")
def root():
    return {"message": "Welcome to KnowledgeAI"}


@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/chat",response_model=ChatResponse)
async def chat(request: ChatRequest):

    try:
        return await llm_service.generate(
            prompt=request.prompt,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="AI model response timed out"
        )

    except (ConnectionError, httpx.ConnectError):
        raise HTTPException(
            status_code=503,
            detail="AI model server is unavailable"
        )
    except ResponseError:
        raise HTTPException(
            status_code=502,
            detail="AI model failed to generate a response"
        )