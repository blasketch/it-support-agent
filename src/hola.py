import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
)

ticket = "El portátil del aula no conecta a la wifi desde esta mañana."

r = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {"role": "system", "content": "Clasifica el ticket en: red, impresión, software, hardware o cuentas. Indica también la prioridad (baja, media, alta). Sé breve."},
        {"role": "user", "content": ticket},
    ],
)

print(r.choices[0].message.content)
print(r.usage)
