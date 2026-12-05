from ollama import Client

client= Client(host="http://localhost:11434")

prompts=[
     "What is Python?"
     "Explain machine learning in three sentences.",
     "Write a Python function that calculates factorial."
]

for prompt in prompts:
    result = client.chat(
        model="qwen3:0.6b",
        messages=[
            {"role":"user","content":prompt}
        ],
        think=False,
        options={
            "temperature":0.3,
            "num_predict":200
        }
    )

    total_seconds = (result.total_duration or 0) /1e9
    generation_seconds=(result.eval_duration or 0) / 1e9

    tokens = result.eval_count or 0

    speed = (
        tokens / generation_seconds
        if generation_seconds > 0
        else 0
    )


    print(f"\nPrompt: {prompt}")
    print(f"Answer: {result.message.content}")
    print(f"Input tokens: {result.prompt_eval_count}")
    print(f"Output tokens: {tokens}")
    print(f"Total latency: {total_seconds:.2f}s")
    print(f"Generation speed: {speed:.2f}tokens/s")

