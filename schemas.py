from pydantic import BaseModel, Field, field_validator, ConfigDict
from decimal import Decimal
from datetime import date


# Day 2 Practical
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


# Day 3 practical
class InvoiceRequest(BaseModel):
    model_config=ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )
    text: str = Field(min_length=10,max_length=10000)


class InvoiceItem(BaseModel):
    model_config=ConfigDict(extra="forbid")
    name: str=Field(min_length=1)
    quantity: int | None = Field(gt=0)
    unit_price: Decimal | None = Field(ge=0,decimal_places=2)


class InvoiceData(BaseModel):
    model_config=ConfigDict(extra="forbid")
    invoice_number: str | None
    supplier: str | None
    invoice_date: date | None
    currency: str | None
    items: list[InvoiceItem]
    reported_total: Decimal | None = Field(ge=0,decimal_places=2)


class InvoiceResponse(BaseModel):
    invoice: InvoiceData
    calculated_total: Decimal | None
    totals_match: bool | None
    requires_review: bool | None
    warnings: list[str]
    model: str
    latency_seconds: float


class DocumentPage(BaseModel):
    page_number: int = Field(ge=1)
    content: str
    character_count: int = Field(ge=0)


class ParsedDocument(BaseModel):
    document_id: str
    filename: str
    file_type: str
    content: str
    character_count: int
    word_count: int
    file_size_bytes: int = Field(
        default=0,
        ge=0
    )
    page_count: int | None = None

    pages: list[DocumentPage] = Field(
        default_factory=list
    )
    parser: str = "unknown"

    processing_seconds: float = Field(
        default=0,
        ge=0
    )
    warnings: list[str] = Field(
        default_factory=list
    )


class InvoiceFileResponse(BaseModel):
    document_id: str
    filename: str
    parsing_seconds: float
    extraction: InvoiceResponse
