"""Deck 10 demo: how 1 dynamic timestamp on line 1 wipes out prefix cache hits.
Run: python3 10-context-engineering/prefix_cache_demo.py
"""


def common_prefix_len(a: list[str], b: list[str]) -> int:
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def simulate(label: str, static_first: bool):
    system = [f"sys_tok_{i}" for i in range(1000)]
    prev: list[str] = []
    total, cached = 0, 0
    for turn in range(1, 6):
        ts = [f"ts_turn_{turn}"]
        user = [f"user_{turn}_tok_{i}" for i in range(50)]
        prompt = (system + ts + user) if static_first else (ts + system + user)
        hit = common_prefix_len(prev, prompt)
        total += len(prompt)
        cached += hit
        prev = prompt
    print(f"{label:28s} -> cached {cached:5d} / {total} tokens ({cached / total * 100:.1f}% hit rate)")


if __name__ == "__main__":
    simulate("Timestamp on Line 1 (BAD)", static_first=False)
    simulate("Static First, Dynamic Last", static_first=True)
