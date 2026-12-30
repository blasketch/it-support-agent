from pydantic import BaseModel, ConfigDict

from clasificador import clasificar, client
from rag import buscar, indexar

PROMPT = """Eres un asistente de soporte IT. Elige el procedimiento que resuelve el ticket.
Si ninguno lo resuelve, responde "ninguno"."""


class Eleccion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    procedimiento: str


class Respuesta(BaseModel):
    procedimiento: str
    pasos: list[str]


def responder(ticket: str) -> Respuesta:
    encontrados = [p for _, p in buscar(ticket)]
    contexto = "\n\n".join(f"[{p['id']}]\n{p['texto']}" for p in encontrados)
    esquema = Eleccion.model_json_schema()
    esquema["properties"]["procedimiento"]["enum"] = [p["id"] for p in encontrados] + ["ninguno"]
    r = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        temperature=0,
        reasoning_effort="low",
        messages=[
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": f"Procedimientos:\n{contexto}\n\nTicket: {ticket}"},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {"name": "respuesta", "strict": True, "schema": esquema},
        },
    )
    elegido = Eleccion.model_validate_json(r.choices[0].message.content).procedimiento
    texto = next((p["texto"] for p in encontrados if p["id"] == elegido), "")
    # Los pasos salen del manual, no del modelo: así no puede añadir nada
    cuerpo = texto.partition("\n")[2]
    pasos = [f.strip().rstrip(".") + "." for f in cuerpo.split(". ") if f.strip()]
    return Respuesta(procedimiento=elegido, pasos=pasos)


if __name__ == "__main__":
    indexar()
    for ticket in [
        "He olvidado mi contraseña y no puedo entrar al correo.",
        "La impresora saca las hojas en blanco.",
        "El proyector del aula no enciende.",
    ]:
        c = clasificar(ticket)
        r = responder(ticket)
        print(f"\n{ticket}\n  {c.categoria} / {c.prioridad}\n  Fuente: {r.procedimiento}")
        for i, paso in enumerate(r.pasos, 1):
            print(f"  {i}. {paso}")
