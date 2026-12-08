from decimal import Decimal

import pytest
from pydantic import ValidationError

from schemas import InvoiceData, InvoiceItem
from services.invoice_service import validate_invoice



def make_invoice(**overrides):
    data = {
        "invoice_number": "INV-001",
        "supplier": "ABC Pharma",
        "invoice_date": "2026-12-01",
        "currency": "ETB",
        "items": [
            {
                "name": "Vitamin C",
                "quantity": 10,
                "unit_price": "100.00" 
            }
        ],
        "reported_total": "1000.00"
    }

    data.update(overrides)
    return InvoiceData.model_validate(data)


def test_valid_invoice():
    invoice=make_invoice()
    total, matches, warnings = (
        validate_invoice(invoice)
    )

    assert total == Decimal("1000.00")
    assert matches is True
    assert warnings ==[]

def test_incorrect_total():
    invoice = make_invoice(
        reported_total="1500.00"
    )
    total, matches,warnings=(
        validate_invoice(invoice)
    )

    assert total == Decimal("1000.00")
    assert matches is False
    assert len(warnings) >0


def test_missing_supplier():

    invoice = make_invoice(supplier=None)

    _, _, warnings = validate_invoice(invoice)

    assert "Missing field: supplier" in warnings

def test_negative_quantity():
    with pytest.raises(ValidationError):
        InvoiceItem(
            name="Vitamin c",
            quantity= -10,
            unit_price="100.00"
        )

def test_missing_price():
    invoice = make_invoice(
        items=[
            {
                "name": "Vitamin C",
                "quantity": 10,
                "unit_price": None
            }
        ]
    )
    total,matches,warnings = (
        validate_invoice(invoice)
    )
    assert total is None
    assert matches is None
    assert len(warnings) > 0

def test_empty_invoice():
    invoice = make_invoice(items=[])
    total,matches,warnings=(
        validate_invoice(invoice)
    )
    assert total is None
    assert matches is None
    assert "No invoice items extracted" in warnings