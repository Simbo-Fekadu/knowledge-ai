
import asyncio
import json
import time
import statistics
from pathlib import Path

from evaluation.metrics import evaluate_invoice
from services.invoice_service import InvoiceService


async def main():

    service = InvoiceService()

    dataset = json.loads(
        Path("datasets/invoices.json").read_text()
    )

    results = []

    for sample in dataset:

        start = time.perf_counter()

        try:

            response = await service.extract(sample["text"])

            prediction = response.invoice.model_dump(
                mode="json"
            )

            scores = evaluate_invoice(
                sample["expected"],
                prediction
            )

            result = {
                "id": sample["id"],
                "valid_response": True,
                "prediction": prediction,
                "expected": sample["expected"],
                **scores
            }

        except Exception as error:

            result = {
                "id": sample["id"],
                "valid_response": False,
                "error": type(error).__name__,
                "precision": 0,
                "recall": 0,
                "f1": 0,
                "exact_match": False
            }

        result["latency"] = round(
            time.perf_counter() - start, 3
        )

        results.append(result)

        print(f"Evaluated invoice {sample['id']}")

    n = len(results)

    summary = {
        "model": service.model,
        "samples": n,
        "valid_response_rate": sum(
            r["valid_response"] for r in results
        ) / n,
        "document_accuracy": sum(
            r["exact_match"] for r in results
        ) / n,
        "mean_precision": statistics.mean(
            r["precision"] for r in results
        ),
        "mean_recall": statistics.mean(
            r["recall"] for r in results
        ),
        "mean_f1": statistics.mean(
            r["f1"] for r in results
        ),
        "mean_latency": statistics.mean(
            r["latency"] for r in results
        )
    }

    Path("reports").mkdir(exist_ok=True)

    filename = service.model.replace(":", "_").replace("/", "_")

    Path(f"reports/eval_{filename}.json").write_text(
        json.dumps({
            "summary": summary,
            "results": results
        }, indent=2)
    )

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
