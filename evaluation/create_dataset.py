import json
from pathlib import Path
from datetime import date,timedelta

products = [
    "Vitamin C 1000mg",
    "Paracetamol 500mg",
    "Amoxicillin 500mg",
    "Zinc 20mg",
    "Oral Rehydration Salts"
]

suppliers = [
    "ABC Pharma",
    "MedLink Supplies",
    "Central Medical Trading"
]

dataset = []

for i in range (1,21):
    supplier = suppliers[(i-1) % len(suppliers)]
    product = products[(i-1) % len(products)]

    quantity = i*5
    price = 50 + i * 10
    total = quantity * price

    invoice_date = (
        date(2026,12,1) + timedelta(days= i-1)
    ).isoformat()

    invoice_number = f"INV-{i:03d}"
    expected = {
        "invoice_number": invoice_number,
        "supplier": supplier,
        "invoice_date": invoice_date,
        "currency": "ETB",
        "items": [
            {
                "name": product,
                "quantity": quantity,
                "unit_price": str(price)
            }
        ],
        "reported_total": str(total)
    }

    if i % 2 == 0:
        text =(
            f"{supplier} issued invoice {invoice_number}"
            f"on {invoice_date}. Purchased {quantity} units "
            f"of {product} at {price} ETB per unit. "
            f"Grand total: {total} ETB."
        )
    else:
        text = (
            f"Invoice: {invoice_number}\n"
            f"Supplier: {supplier}\n"
            f"Date: {invoice_date}\n"
            f"Currency: ETB\n"
            f"{product} | Quantity {quantity} | Price {price}\n"
            f"Total: {total}"
        )
    dataset.append({
        "id": i,
        "text": text,
        "expected": expected
    })
path = Path(__file__).resolve().parent.parent / "datasets" / "invoices.json"
path.parent.mkdir(parents=True, exist_ok=True)

path.write_text(
    json.dumps(dataset,indent=2),
    encoding="utf-8"
)


print(f"Created {len(dataset)} evaluation examples")