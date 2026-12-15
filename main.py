import httpx
from fastapi import FastAPI, HTTPException,Request
from fastapi.responses import JSONResponse
from ollama import ResponseError

from schemas import ChatRequest, ChatResponse, InvoiceRequest,InvoiceResponse
from services.llm_service import llm_service
from services.invoice_service import invoice_service
from pydantic import ValidationError
from logging_config import configure_logging
from exceptions import (LLMUnavailableError, LLMTimeoutError, LLMResponseError)
from fastapi.responses import StreamingResponse
from routers.documents import router as document_router

app = FastAPI(
    title="KnowledgeAI",
    version = "0.2.0"
)

app.include_router(document_router)


@app.exception_handler(LLMUnavailableError)
async def handle_unavailable(
    request: Request,
    error: LLMUnavailableError
):
    return JSONResponse(
        status_code=503,
        content={
            "error": "MODEL_UNAVAILABLE",
            "message": "AI service is temporarily unavailable."
        }
    )


@app.exception_handler(LLMTimeoutError)
async def handle_timeout(
    request: Request,
    error: LLMTimeoutError
):
    return JSONResponse(
        status_code=504,
        content={
            "error": "MODEL_TIMEOUT",
            "message": "AI inference exceeded its time limit."
        }
    )

@app.exception_handler(LLMResponseError)
async def handle_model_error(
    request: Request,
    error: LLMResponseError
):
    return JSONResponse(
        status_code=502,
        content={
            "error": "MODEL_ERROR",
            "message":"AI service returned an invalid response."
        }
    )

@app.get("/")
def root():
    return {"message": "Welcome to KnowledgeAI"}


@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/chat",response_model=ChatResponse)
async def chat(request: ChatRequest):

    return await llm_service.generate(
        prompt=request.prompt,
        temperature=request.temperature,
        max_tokens=request.max_tokens
    )

# for the Invoice Extraction Steps

@app.post(
    "/invoices/extract",
    response_model=InvoiceResponse
)
async def extract_invoice(
    request: InvoiceRequest
):
    try:
        return await invoice_service.extract(
            request.text
        )
    except (httpx.TimeoutException, TimeoutError):
        raise HTTPException(
            status_code=504,
            detail="Invoice extraction timed out"
        )
    except ValidationError:
        raise HTTPException(
            status_code=502,
            detail="Model returned invalid invoice data"
        )
    except (ConnectionError, httpx.ConnectError):
        raise HTTPException(
            status_code=503,
            detail="Model server is unavailable"
        )
    except ResponseError:
        raise HTTPException(
            status_code=502,
            detail="Model extraction failed"
        )

@app.post("/chat/stream")
async def stream_chat(request: ChatRequest):
    return StreamingResponse(
        llm_service.stream(
            prompt=request.prompt,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        ),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )
# DAY 4
configure_logging()


