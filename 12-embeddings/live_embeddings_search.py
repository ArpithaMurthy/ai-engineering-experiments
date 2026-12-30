"""Live embeddings comparison using real vectors from Ollama, OpenAI, or Gemini!
For local Ollama, first run: ollama pull nomic-embed-text
Install: pip install -r requirements.txt
Run: python 12-embeddings/live_embeddings_search.py
"""

import math
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("LLM_API_KEY", "ollama"),
)
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    return dot / (na * nb)


texts = [
    "card declined",
    "Failed Payment Troubleshooting",
    "How to configure SSO login",
]

resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
vecs = [d.embedding for d in resp.data]
print(f"Model: {EMBED_MODEL} | Vector dimension: {len(vecs[0])}\n")

q = vecs[0]
for label, vec in zip(texts[1:], vecs[1:]):
    print(f"cosine({texts[0]!r}, {label!r}) = {cosine(q, vec):.4f}")
