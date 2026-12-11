from tenacity import (retry, stop_after_attempt, wait_exponential, retry_if_exception_type)

attempt = 0

@retry(    # @retry wraps the function with retry behavior
    stop=stop_after_attempt(3),

    wait=wait_exponential(
        multiplier=1,min=1,max=4
    ),
    retry=retry_if_exception_type(
        ConnectionError
    ),

    reraise=True
)
def unreliable_service():
    global attempt
    attempt +=1

    print(f"Attempt {attempt}")

    if attempt <3:
        raise ConnectionError(
            "Service temporarily unavailable"
        )
    return "Success!"

print(unreliable_service())   # The first attempt fails, Tenacity waits, retries and eventually succeeds.