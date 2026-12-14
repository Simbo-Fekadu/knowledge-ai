
from evaluation.model_selection import (
    select_model
)

from prompts.invoice_prompts import (
    get_invoice_prompt
)

import pytest


def make_report(
    model="test-model",
    f1=0.90,
    valid_rate=1.0,
    latency=5.0,
    p95=8.0
):

    return {
        "model": model,
        "mean_f1": f1,
        "valid_response_rate": valid_rate,
        "mean_latency": latency,
        "p95_latency": p95
    }


def test_select_fastest_eligible_model():

    reports = [
        make_report(
            model="slow",
            f1=0.95,
            latency=8
        ),
        make_report(
            model="fast",
            f1=0.90,
            latency=3
        )
    ]

    result = select_model(reports)

    assert result["model"] == "fast"


def test_reject_low_quality():

    reports = [
        make_report(f1=0.70)
    ]

    assert select_model(reports) is None


def test_reject_high_latency():

    reports = [
        make_report(p95=30)
    ]

    assert select_model(reports) is None


def test_reject_low_valid_rate():

    reports = [
        make_report(valid_rate=0.80)
    ]

    assert select_model(reports) is None


def test_empty_reports():

    assert select_model([]) is None


def test_prompt_versions_differ():

    schema = {"type": "object"}

    first = get_invoice_prompt(
        "v1",
        schema
    )

    second = get_invoice_prompt(
        "v2",
        schema
    )

    assert first != second


def test_unknown_prompt_version():

    with pytest.raises(ValueError):

        get_invoice_prompt(
            "unknown",
            {"type": "object"}
        )
