from ollama import Client

client =Client(host="http://localhost:11434")
response = client.chat(
    model="qwen3:0.6b",
    messages=[
        {
            "role": "system",
            "content":"You are a helpful AI engineering tutor.",
        },
        {
            "role": "user",
            "content": "Explain machine learning in simple terms."
        }
    ],
    think =False,
    options={
        "temperature":0.3, # the greater the number the crazier the answer becomes, you might even get yourself some emojis
        "num_predict":200  # make the number less and you might see your answers short, might even cut from the total
    }
)
print(response.message.content)