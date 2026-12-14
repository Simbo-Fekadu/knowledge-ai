from decimal import Decimal

def normalize(value, field):
    if value is None:
        return None
    if field in {"unit_price", "reported_total"}:
        return Decimal(str(value))
    if isinstance(value,str):
        return " ".join(value.casefold().split())
    return value


def invoice_facts(invoice):
    facts= set()
    for field in [
        "invoice_number",
        "supplier",
        "invoice_date",
        "currency",
        "reported_total"
    ]:
        value = normalize(invoice.get(field),field)
        if value is not None:
            facts.add((field,value))
    for i,item in enumerate(invoice.get("items",[])):
        for field in ["name","quantity","unit_price"]:
            value = normalize(item.get(field),field)

            if value is not None:
                facts.add((f"items.{i}.{field}",value))
    return facts


def evaluate_invoice(expected, predicted):

    expected_facts = invoice_facts(expected)
    predicted_facts = invoice_facts(predicted)

    tp = len(expected_facts & predicted_facts)
    fp = len(predicted_facts - expected_facts)
    fn = len(expected_facts - predicted_facts)

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "exact_match": expected_facts == predicted_facts
    }
