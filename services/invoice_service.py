from decimal import Decimal
from schemas import InvoiceData,InvoiceResponse
import os,time,json
from ollama import AsyncClient

from prompts.invoice_prompts import (
    get_invoice_prompt
)

def validate_invoice(invoice: InvoiceData):
    warnings= []

    required_fields=[
        "invoice_number",
        "supplier",
        "invoice_date",
        "currency",
        "reported_total"
    ]

    for field in required_fields:
        if getattr(invoice,field) is None:
            warnings.append(
                f"Missing field: {field}"
            )

    if not invoice.items:
        warnings.append("No invoice items extracted")

    calculated_total=Decimal("0.00")
    can_calculate=bool(invoice.items)


    for item in invoice.items:
        if item.quantity is None:
            warnings.append(
                f"Missing quantity: {item.name}"
            )
            can_calculate = False

        if item.unit_price is None:
            warnings.append(
                f"Missing unit price: {item.name}"
            )
            can_calculate= False
        if (item.quantity is not None and item.unit_price is not None):
            calculated_total +=(
                item.quantity * item.unit_price
            )
    if not can_calculate:
        calculated_total = None

    totals_match = None

    if (invoice.reported_total is not None and calculated_total is not None):
        totals_match=(
            calculated_total == invoice.reported_total
        )

        if not totals_match:
            warnings.append(
                "Reported total does not match calculated total"
            )

    return calculated_total, totals_match, warnings


class InvoiceService:
    def __init__(self):
        self.model=os.getenv(
            "LLM_MODEL",
            "qwen3:0.6b"
        )

        self.prompt_version = os.getenv(
            "INVOICE_PROMPT_VERSION",
            "v2"
        )

        self.client = AsyncClient(
            host="http://localhost:11434",
            timeout=120.0
        )

    async def extract(
            self,
            text: str
    ) -> InvoiceResponse:
        start= time.perf_counter()
        schema=InvoiceData.model_json_schema()
        system_prompt = get_invoice_prompt(
            self.prompt_version,
            schema
        )
        result = await self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": text
                }
            ],
            format=schema,
            think=False,
            stream=False,
            options={
                "temperature":0,
                "num_ctx":8192,
                "num_predict":1024
            }
        )
        invoice = InvoiceData.model_validate_json(
            result.message.content
        )

        total,totals_match,warnings=(
            validate_invoice(invoice)
        )

        latency=time.perf_counter()-start

        return InvoiceResponse(
            invoice=invoice,
            calculated_total=total,
            totals_match=totals_match,
            requires_review=True,
            warnings=warnings,
            model=result.model or self.model,
            latency_seconds=round(latency, 3)
        )

invoice_service = InvoiceService()





