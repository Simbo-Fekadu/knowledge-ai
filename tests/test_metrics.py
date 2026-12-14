
from evaluation.metrics import evaluate_invoice


def test_perfect_prediction():

    invoice = {
        "supplier": "ABC Pharma",
        "reported_total": "100.00"
    }

    result = evaluate_invoice(invoice, invoice)

    assert result["f1"] == 1.0
    assert result["exact_match"] is True


def test_incorrect_prediction():

    expected = {
        "supplier": "ABC Pharma",
        "reported_total": "100"
    }

    predicted = {
        "supplier": "ABC Pharma",
        "reported_total": "200"
    }

    result = evaluate_invoice(expected, predicted)

    assert result["precision"] == 0.5
    assert result["recall"] == 0.5
    assert result["exact_match"] is False


def test_decimal_normalization():

    result = evaluate_invoice(
        {"reported_total": "100.00"},
        {"reported_total": "100"}
    )

    assert result["exact_match"] is True
