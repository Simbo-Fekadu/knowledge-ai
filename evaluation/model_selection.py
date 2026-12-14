
def select_model(
    reports,
    minimum_f1=0.85,
    minimum_valid_rate=0.95,
    maximum_p95_latency=15.0
):

    eligible = []

    for report in reports:

        meets_quality = (
            report["mean_f1"] >= minimum_f1
        )

        meets_reliability = (
            report["valid_response_rate"]
            >= minimum_valid_rate
        )

        meets_latency = (
            report["p95_latency"]
            <= maximum_p95_latency
        )

        if (
            meets_quality
            and meets_reliability
            and meets_latency
        ):

            eligible.append(report)

    if not eligible:

        return None

    return min(
        eligible,
        key=lambda row: (
            row["mean_latency"],
            -row["mean_f1"]
        )
    )

if __name__ == "__main__":

    from evaluation.compare_models import (
        load_reports
    )

    reports = load_reports()

    if len({
        row["dataset_sha256"]
        for row in reports
    }) > 1:

        raise ValueError(
            "Dataset versions do not match"
        )

    selected = select_model(reports)

    if selected is None:

        print(
            "No configuration satisfies "
            "the minimum requirements."
        )

    else:

        print(
            "Selected model:",
            selected["model"]
        )

        print(
            "Selected prompt:",
            selected["prompt_version"]
        )

        print(
            "F1:",
            selected["mean_f1"]
        )
