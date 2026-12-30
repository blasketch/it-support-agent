import json
import sys

from clasificador import clasificar

ruta = sys.argv[1] if len(sys.argv) > 1 else "data/tickets/eval.jsonl"
with open(ruta, encoding="utf-8") as f:
    casos = [json.loads(linea) for linea in f if linea.strip()]

aciertos = {"categoria": 0, "prioridad": 0}
for c in casos:
    r = clasificar(c["ticket"])
    for campo in aciertos:
        if getattr(r, campo) == c[campo]:
            aciertos[campo] += 1
        else:
            print(f"FALLO {campo}: {c['ticket']} | esperado {c[campo]}, "
                  f"obtenido {getattr(r, campo)} | {r.motivo}")

for campo, n in aciertos.items():
    print(f"{campo}: {n}/{len(casos)}")
