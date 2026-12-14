
import json

from pathlib import Path


def load_reports():

    summaries = []

    for path in Path("reports").glob(
        "benchmark_*.json"
    ):

        report = json.loads(
            path.read_text(encoding="utf-8")
        )

        summary = report["summary"]

        # Keep final test results separate.
        if summary["dataset"] != "development.json":
            continue

        summaries.append(summary)

    return summaries


def main():

    reports = load_reports()

    if not reports:

        print("No development benchmarks found.")

        return

    dataset_hashes = {
        report["dataset_sha256"]
        for report in reports
    }

    if len(dataset_hashes) != 1:

        raise ValueError(
            "Reports contain different dataset versions. "
            "Run comparable experiments first."
        )

    reports.sort(
        key=lambda row: (
            -row["mean_f1"],
            row["mean_latency"]
        )
    )

    print(
        f"{'Model':<17}"
        f"{'Prompt':<9}"
        f"{'F1':>8}"
        f"{'Valid':>9}"
        f"{'Exact':>9}"
        f"{'P95':>9}"
    )

    print("-" * 61)

    for row in reports:

        print(
            f"{row['model']:<17}"
            f"{row['prompt_version']:<9}"
            f"{row['mean_f1']:>8.3f}"
            f"{row['valid_response_rate']:>9.1%}"
            f"{row['document_accuracy']:>9.1%}"
            f"{row['p95_latency']:>8.2f}s"
        )


if __name__ == "__main__":
    main()
