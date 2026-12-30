Primer push con README del proyecto para mi portfolio
## Evaluación del clasificador

Modelo: openai/gpt-oss-120b (Groq). Datos ficticios.

| Conjunto | Casos | Categoría | Prioridad |
|---|---|---|---|
| Ajuste | 13 | 13/13 | 13/13 |
| Reservado | 4 | 4/4 | 4/4 |

Limitación: la muestra es demasiado pequeña para estimar la precisión real.

    python src/evaluar.py
    python src/evaluar.py data/tickets/test.jsonl
