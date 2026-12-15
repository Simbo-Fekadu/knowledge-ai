
import json
import statistics

from pathlib import Path

from services.document_service import (
    DocumentService,
    SUPPORTED_TYPES
)


def main():

    service = DocumentService()

    results = []

    for path in sorted(

        Path("data/raw").iterdir()

    ):

        if not path.is_file():

            continue

        if path.suffix.lower() not in SUPPORTED_TYPES:

            continue

        try:

            result = service.parse(
                path,
                path.name
            )

            row = {
                "filename": path.name,

                "file_type": result.file_type,

                "parser": result.parser,

                "file_size_bytes": (
                    result.file_size_bytes
                ),

                "characters": (
                    result.character_count
                ),

                "words": result.word_count,

                "pages": result.page_count,

                "latency": (
                    result.processing_seconds
                ),

                "warnings": result.warnings,

                "success": True
            }

        except Exception as error:

            row = {
                "filename": path.name,
                "success": False,
                "error": type(error).__name__
            }

        results.append(row)

        print(row)


    successful = [

        row for row in results

        if row["success"]
    ]

    summary = {

        "documents": len(results),

        "successful": len(successful),

        "success_rate": (
            len(successful) / len(results)
            if results else 0
        ),

        "mean_latency": (
            statistics.mean(
                row["latency"]
                for row in successful
            )
            if successful else None
        )
    }

    output = Path(
        "reports/document_benchmark.json"
    )

    output.parent.mkdir(
        exist_ok=True
    )

    output.write_text(

        json.dumps({

            "summary": summary,

            "results": results

        }, indent=2),

        encoding="utf-8"
    )

    print("\nSummary:")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":

    main()
