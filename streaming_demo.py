import asyncio


async def generate_response():
    words=[
        "Artificial",
        " intelligence",
        " is",
        " transforming",
        " the",
        " world."
    ]

    for word in words:
        await asyncio.sleep(0.4)
        yield word

async def main():
    async for chunk in generate_response():
        print(chunk, end="", flush= True)

    print()

asyncio.run(main())