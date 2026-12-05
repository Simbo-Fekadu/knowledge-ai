from pydantic import BaseModel, Field, field_validator

class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1,max_length=2000)
    temperature: float = Field(default=0.3,ge=0,le=2)
    max_tokens: int = Field(default=200,ge=1,le=1000)

    @field_validator("prompt")
    @classmethod
    def validate_prompt(cls,value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("prompt cannot be blank")
        return value

class ChatResponse(BaseModel):
    response: str
    model: str
    input_tokens: int
    output_tokens: int
    latency_seconds: float