from pathlib import Path

from fastembed import TextEmbedding
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

MODELO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

embedder = TextEmbedding(model_name=MODELO)
db = QdrantClient(":memory:")


def cargar_fragmentos() -> list[dict[str, str]]:
    fragmentos = []
    for ruta in sorted(Path("data/manuales").glob("*.md")):
        for bloque in ruta.read_text(encoding="utf-8").split("\n## ")[1:]:
            titulo, _, texto = bloque.partition("\n")
            fragmentos.append(
                {"id": f"{ruta.stem}: {titulo.strip()}", "texto": f"{titulo}\n{texto.strip()}"}
            )
    return fragmentos


def indexar() -> None:
    fragmentos = cargar_fragmentos()
    vectores = list(embedder.embed([f["texto"] for f in fragmentos]))
    db.create_collection(
        "manuales",
        vectors_config=VectorParams(size=len(vectores[0]), distance=Distance.COSINE),
    )
    db.upsert(
        "manuales",
        points=[
            PointStruct(id=i, vector=v.tolist(), payload=f)
            for i, (f, v) in enumerate(zip(fragmentos, vectores))
        ],
    )


def buscar(consulta: str, k: int = 3) -> list[tuple[float, dict[str, str]]]:
    vector = next(iter(embedder.embed([consulta]))).tolist()
    puntos = db.query_points("manuales", query=vector, limit=k).points
    return [(p.score, p.payload) for p in puntos]


if __name__ == "__main__":
    indexar()
    pruebas = [
        ("El portátil no conecta a la wifi.", "red: Sin conexión wifi"),
        ("El ordenador no obtiene dirección IP.", "red: Sin dirección IP"),
        ("La impresora saca las hojas en blanco.", "impresion: Hojas en blanco"),
        ("Nadie puede imprimir.", "impresion: La cola está bloqueada"),
        ("He olvidado mi contraseña.", "cuentas: Contraseña olvidada"),
        ("Mi cuenta aparece bloqueada.", "cuentas: Cuenta bloqueada"),
    ]
    aciertos = 0
    for consulta, esperado in pruebas:
        ids = [p["id"] for _, p in buscar(consulta)]
        aciertos += ids[0] == esperado
        print(f"{consulta} -> {ids}")
    print(f"Primer resultado correcto: {aciertos}/{len(pruebas)}")
