from openai import OpenAI

client = OpenAI()

response = clinet.responses.create(
    input="what is cs50",
    model="gpt-5"
)
print(response.output_text)