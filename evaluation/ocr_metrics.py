
def edit_distance(reference, prediction):

    previous = list(
        range(len(prediction) + 1)
    )

    for i, ref_value in enumerate(
        reference,
        start=1
    ):

        current = [i]

        for j, predicted_value in enumerate(
            prediction,
            start=1
        ):

            substitution_cost = (
                0
                if ref_value == predicted_value
                else 1
            )

            current.append(

                min(

                    previous[j] + 1,

                    current[j - 1] + 1,

                    previous[j - 1]
                    + substitution_cost
                )
            )

        previous = current

    return previous[-1]


def character_error_rate(
    reference: str,
    prediction: str
):

    if not reference:

        raise ValueError(
            "Reference must not be empty"
        )

    errors = edit_distance(
        list(reference),
        list(prediction)
    )

    return errors / len(reference)


def word_error_rate(
    reference: str,
    prediction: str
):

    reference_words = reference.split()

    predicted_words = prediction.split()

    if not reference_words:

        raise ValueError(
            "Reference must contain words"
        )

    errors = edit_distance(
        reference_words,
        predicted_words
    )

    return errors / len(reference_words)


if __name__ == "__main__":

    reference = "Vitamin C 500mg"

    prediction = "Vitamin C 5OOmg"

    cer = character_error_rate(
        reference,
        prediction
    )

    wer = word_error_rate(
        reference,
        prediction
    )

    print(f"CER: {cer:.2%}")

    print(f"WER: {wer:.2%}")
