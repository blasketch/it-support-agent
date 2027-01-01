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

## Recuperación y respuesta (RAG)

Embeddings multilingües locales (fastembed) y Qdrant en memoria, sobre manuales ficticios.

- Recuperación: 6/6 en el primer resultado, con casos fáciles y 6 fragmentos.
- El modelo solo elige el procedimiento y los pasos salen del manual. En una prueba con texto libre añadió pasos que no estaban en él.
