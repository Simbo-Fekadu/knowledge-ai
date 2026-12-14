
import argparse
import asyncio
import hashlib
import json
import math
import statistics
import time

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from evaluation.metrics import evaluate_invoice

from services.invoice_service import InvoiceService


def percentile(values, p):

    ordered = sorted(values)

    index = max(
        0,
        math.ceil(p * len(ordered)) - 1
    )

    return ordered[index]


async def benchmark(dataset_path):

    service = InvoiceService()

    path = Path(dataset_path)

    raw_data = path.read_bytes()

    dataset = json.loads(raw_data)

    if not dataset:
        raise ValueError("Dataset is empty")

    dataset_hash = hashlib.sha256(
        raw_data
    ).hexdigest()

    results = []

    # Warm-up: excluded from measured results.
    warmup_text = (
        "Invoice WARMUP. Supplier Demo. "
        "Currency ETB. Test item, 1 unit, "
        "unit price 10. Total 10."
    )

    try:

        await service.extract(warmup_text)

    except Exception as error:

        print(
            "Warm-up failed:",
            type(error).__name__
        )

    for sample in dataset:

        start = time.perf_counter()

        result = {
            "id": sample["id"],
            "expected": sample["expected"]
        }

        try:

            response = await service.extract(
                sample["text"]
            )

            prediction = (
                response.invoice.model_dump(
                    mode="json"
                )
            )

            scores = evaluate_invoice(
                sample["expected"],
                prediction
            )

            result.update({
                "valid_response": True,
                "prediction": prediction,
                "totals_match": response.totals_match,
                "warnings": response.warnings,
                **scores
            })

        except Exception as error:

            result.update({
                "valid_response": False,
                "error": type(error).__name__,
                "precision": 0,
                "recall": 0,
                "f1": 0,
                "exact_match": False
            })

        result["latency"] = round(
            time.perf_counter() - start,
            3
        )

        results.append(result)

        print(
            f"Example {sample['id']}: "
            f"F1={result['f1']:.3f}, "
            f"{result['latency']}s"
        )

    latencies = [
        row["latency"]
        for row in results
    ]

    n = len(results)

    summary = {
        "model": service.model,
        "prompt_version": service.prompt_version,
        "dataset": path.name,
        "dataset_sha256": dataset_hash,
        "samples": n,

        "valid_response_rate": sum(
            row["valid_response"]
            for row in results
        ) / n,

        "document_accuracy": sum(
            row["exact_match"]
            for row in results
        ) / n,

        "mean_precision": statistics.mean(
            row["precision"]
            for row in results
        ),

        "mean_recall": statistics.mean(
            row["recall"]
            for row in results
        ),

        "mean_f1": statistics.mean(
            row["f1"]
            for row in results
        ),

        "mean_latency": statistics.mean(
            latencies
        ),

        "p50_latency": statistics.median(
            latencies
        ),

        "p95_latency": percentile(
            latencies,
            0.95
        )
    }

    report = {
        "summary": summary,
        "results": results,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }

    model_name = (
        service.model
        .replace(":", "_")
        .replace("/", "_")
    )

    run_id = uuid4().hex[:8]

    filename = (
        f"benchmark_{model_name}_"
        f"{service.prompt_version}_"
        f"{path.stem}_{run_id}.json"
    )

    output = Path("reports") / filename

    output.parent.mkdir(exist_ok=True)

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(json.dumps(summary, indent=2))

    print(f"\nReport saved: {output}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        default="datasets/development.json"
    )

    args = parser.parse_args()

    asyncio.run(
        benchmark(args.dataset)
    )
