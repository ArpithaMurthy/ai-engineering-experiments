"""Decks 13-16 demo: RRF hybrid search, citation verifier, and abstention gate.
Zero dependencies. Run: python3 13-16-rag-pipeline/hybrid_rrf_demo.py
"""

import re


def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranked_list in rankings:
        for rank, doc_id in enumerate(ranked_list, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


def verify_citations(answer: str, valid_ids: set[str]) -> list[str]:
    cited = set(re.findall(r"\[(S\d+)\]", answer))
    return sorted(cited - valid_ids)


if __name__ == "__main__":
    bm25_top = ["doc_err504", "doc_billing", "doc_faq"]
    vec_top = ["doc_retry", "doc_err504", "doc_timeout"]
    print("=== 1. Reciprocal Rank Fusion (BM25 + Vectors) ===")
    for doc_id, score in rrf_fuse([bm25_top, vec_top]):
        print(f"  {doc_id:14s} score={score:.5f}")

    print("\n=== 2. Citation Verifier ===")
    valid = {"S1", "S2", "S3"}
    draft = "Retry ERR_504 with jitter [S1]. Cap retries at 3 [S9]."
    bad = verify_citations(draft, valid)
    print(f"Draft: {draft}")
    print(f"Invalid/hallucinated citations caught: {bad}")
