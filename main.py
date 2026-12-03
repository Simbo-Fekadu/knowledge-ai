from fastapi import FastAPI
from pydantic import BaseModel,Field

app = FastAPI(
    title="KnowledgeAI",
    version="0.1.0"
)


@app.get("/")
def root():
    return {"message": "Welcome to Knowledge AI"}

@app.get("/health")
def health():
    return{"status": "healthy"}

class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    response: str
    model: str


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    return ChatResponse(
        response=f"You asked: {request.prompt}",
        model="mock-model"
    )