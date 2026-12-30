"""Deck 12 demo: Cosine vs Dot Product vs L2 + Matryoshka truncation.
Zero dependencies. Run: python3 12-embeddings/cosine_and_mrl.py
"""

import math


def l2_norm(v: list[float]) -> float:
    return math.sqrt(sum(x * x for x in v))


def normalize(v: list[float]) -> list[float]:
    n = l2_norm(v)
    return [x / n for x in v]


def dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def cosine(a: list[float], b: list[float]) -> float:
    return dot(a, b) / (l2_norm(a) * l2_norm(b))


def l2_distance(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


if __name__ == "__main__":
    q = normalize([0.80, 0.55, 0.10, 0.05, 0.02, 0.01])
    match = normalize([0.78, 0.58, 0.08, 0.04, 0.01, 0.02])
    other = normalize([0.05, 0.10, 0.90, 0.40, 0.05, 0.03])

    for name, doc in [("terminate subscription", match), ("configure SSO login", other)]:
        print(f"{name:24s} | cos={cosine(q, doc):.4f} | dot={dot(q, doc):.4f} | L2={l2_distance(q, doc):.4f}")

    q_mrl = normalize(q[:3])
    m_mrl = normalize(match[:3])
    o_mrl = normalize(other[:3])
    print("\nAfter MRL slice (50% fewer dims):")
    print(f"match cos={cosine(q_mrl, m_mrl):.4f} | other cos={cosine(q_mrl, o_mrl):.4f}")
