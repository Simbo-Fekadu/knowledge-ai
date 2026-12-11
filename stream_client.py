
import json
import httpx


url = "http://localhost:8000/chat/stream"

payload = {
    "prompt": "Explain neural networks.",
    "temperature": 0.3,
    "max_tokens": 200
}

completed = False

with httpx.stream(
    "POST",
    url,
    json=payload,
    timeout=200.0
) as response:

    response.raise_for_status()

    for line in response.iter_lines():

        if not line:
            continue

        event = json.loads(line)

        if event["type"] == "token":

            print(
                event["content"],
                end="",
                flush=True
            )

        elif event["type"] == "done":

            completed = True

            print("\n\nGeneration completed.")

            print(
                "Latency:",
                event["latency_seconds"]
            )

            print(
                "Time to first token:",
                event["time_to_first_token"]
            )

            print(
                "Output tokens:",
                event["output_tokens"]
            )

        elif event["type"] == "error":

            print(
                "\nStream error:",
                event["message"]
            )

            break

if not completed:
    print("\nResponse was not completed.")
