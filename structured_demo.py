import json 

from pydantic import BaseModel, Field
from ollama import Client

class Person(BaseModel):
    name: str
    age:int = Field(ge=0,le=150)
    occupation: str | None


# print(
#     json.dumps(
#         Person.model_json_schema(),
#         indent=2
#     )
# )


client = Client(host="http://localhost:11434")

response = client.chat(
    model="qwen3:0.6b",
    messages=[
        {
            "role":"system",
            "content":(
                "Extract information from the supplied text. "
                "Never invent missing information. "
                "Return null for unknown occupations."
            )
        },
        {
            "role":"user",
            "content": (
                "Abebe is 25 years old."
            )
        }
    ],
    format=Person.model_json_schema(),
    think=False,
    options={
        "temperature":0,
        "num_predict":256
    }
)

person = Person.model_validate_json(
    response.message.content
)


print(person)
print(person.model_dump_json(indent=2))