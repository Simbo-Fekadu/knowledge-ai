import asyncio
import time

async def simulate_ai_request(name):
    print(f"Starting request {name}")
    await asyncio.sleep(3)
    print(f"Finished request {name}") 

async def main():
    start = time.perf_counter()
    await simulate_ai_request("A")
    await simulate_ai_request("B")
    await simulate_ai_request("C")
    # await asyncio.gather(
    #     simulate_ai_request("A"),
    #     simulate_ai_request("B"),
    #     simulate_ai_request("C")
    # )

    print(f"Duration: {time.perf_counter() - start:.2f}s")

asyncio.run(main())


