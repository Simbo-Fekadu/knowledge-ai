import httpx
from fastapi import FastAPI, HTTPException
from ollama import ResponseError

from schemas import ChatRequest, ChatResponse, InvoiceRequest,InvoiceResponse
from services.llm_service import llm_service
from services.invoice_service import invoice_service
from pydantic import ValidationError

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



# for the Invoice Extraction Steps

@app.post(
    "/invoices/extract",
    response_model=InvoiceResponse
)
async def extract_invoice(
    request:InvoiceRequest
):
    try:
        return await invoice_service.extract(
            request.text
        )
    except ValidationError:
        raise HTTPException(
            status_code=504,
            detail="Invoice extraction timed out"
        )
    except (ConnectionError,httpx.ConnectError):
            raise HTTPException(
                status_code=503,
                detail="Model server is unavailable"
            )
    except ResponseError:
        raise HTTPException(
            status_code=502,
            detail="Model extraction failed"
        )
    except ValidationError:
        raise HTTPException(
            status_code=502, 
            detail="Model returned invalid invoice data"
            )