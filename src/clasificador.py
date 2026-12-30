import os
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ConfigDict

load_dotenv()
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
    max_retries=5
)

class Clasificacion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    categoria: Literal["red", "impresion", "software", "hardware", "cuentas"]
    prioridad: Literal["baja", "media", "alta"]
    motivo: str

PROMPT = """Clasifica tickets de soporte IT.

Categoría:
- red: conectividad (wifi, cable, internet, acceso a la red o a páginas).
- impresion: impresoras, escaneado y colas de impresión.
- software: instalación, funcionamiento o configuración de programas.
- hardware: equipos y periféricos físicos, salvo impresoras.
- cuentas: contraseñas, inicio de sesión, bloqueos y permisos.

Prioridad:
- alta: afecta a varias personas, o el ticket dice que hay una clase o servicio parado.
- media: un problema que afecta a una sola persona o equipo.
- baja: petición o mejora, sin que nada falle.

No supongas datos que no estén en el ticket. Mencionar un lugar (aula, planta) no significa que afecte a varias personas.
En el motivo, explica en una frase qué criterio aplicas. No repitas el ticket."""

def clasificar(ticket: str) -> Clasificacion:
    r = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        temperature=0,
        reasoning_effort="low",
        messages=[
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": ticket},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "clasificacion",
                "strict": True,
                "schema": Clasificacion.model_json_schema(),
            },
        },
    )
    return Clasificacion.model_validate_json(r.choices[0].message.content)

if __name__ == "__main__":
    tickets = [
        "El portátil del aula no conecta a la wifi desde esta mañana.",
        "Nadie de la planta 2 puede imprimir.",
        "¿Podéis instalarme un editor de PDF cuando tengáis un hueco?",
        "He olvidado mi contraseña y no puedo entrar al correo.",
    ]
    for t in tickets:
        print(t, "->", clasificar(t).model_dump())