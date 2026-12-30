"""Zero-dependency demos for Deck 07: Open-Weight Models, Quantization & VRAM Math.
Run: python3 07-quantization-and-vram/vram_and_breakeven.py
"""


def demo_4bit_quantization():
    weights = [0.1372, -0.0418, 0.0891, -0.1105, 0.0244, -0.0672]
    max_abs = max(abs(w) for w in weights)
    scale = max_abs / 7.0
    quantized = [round(w / scale) for w in weights]
    dequantized = [round(q * scale, 4) for q in quantized]
    print("=== 1. 4-Bit Block Quantization Example ===")
    print(f"Original FP16 : {weights}")
    print(f"Shared scale  : {scale:.5f}")
    print(f"4-bit ints    : {quantized}")
    print(f"Dequantized   : {dequantized}")
    print(f"Real bytes/param (group of 32 + FP16 scale): {(16 + 2) / 32:.3f} B/param\n")


def kv_cache_gb(layers, kv_heads, head_dim, seq_len, users, bytes_per_elem=2):
    bytes_per_tok = 2 * layers * kv_heads * head_dim * bytes_per_elem
    total_bytes = bytes_per_tok * seq_len * users
    return bytes_per_tok, total_bytes / (1024 ** 3)


def demo_vram_sizing():
    print("=== 2. Llama-3 70B Q4 VRAM Sizing (32k context) ===")
    bpt, kv_1 = kv_cache_gb(layers=80, kv_heads=8, head_dim=128, seq_len=32768, users=1)
    _, kv_16 = kv_cache_gb(layers=80, kv_heads=8, head_dim=128, seq_len=32768, users=16)
    weights_gb = 42.0
    print(f"KV per token  : {bpt:,} bytes ({bpt / 1024:.0f} KiB/tok)")
    print(f"1 user  total : ({weights_gb} + {kv_1:.1f}) * 1.15 = {(weights_gb + kv_1) * 1.15:.1f} GB")
    print(f"16 users total: ({weights_gb} + {kv_16:.1f}) * 1.15 = {(weights_gb + kv_16) * 1.15:.1f} GB\n")


def demo_breakeven():
    print("=== 3. Self-Hosted ($3/hr GPU) vs Cloud API ($0.40 / 1M tok) ===")
    gpu_cost_per_hr = 3.00
    max_tok_per_hr = 5_400_000
    for util in (0.10, 0.45, 0.80):
        effective_tok_m = (max_tok_per_hr * util) / 1_000_000
        cost_per_m = gpu_cost_per_hr / effective_tok_m
        verdict = "Cloud API cheaper" if cost_per_m > 0.40 else "Self-hosted cheaper"
        print(f"Util {int(util*100):2d}% -> ${cost_per_m:.2f} / 1M tok  ({verdict})")


if __name__ == "__main__":
    demo_4bit_quantization()
    demo_vram_sizing()
    demo_breakeven()
