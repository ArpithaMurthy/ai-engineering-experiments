// Run: node 06-llm-apis-streaming/demo_sse_abort_backoff.mjs
// Zero dependencies — simulates SSE chunks, AbortController cancellation, and Retry-After + full jitter.

export function retryDelayMs(attempt, retryAfterHeader = null, baseMs = 1000, capMs = 16000) {
  if (retryAfterHeader != null) return Number(retryAfterHeader) * 1000;
  const expCap = Math.min(capMs, baseMs * 2 ** attempt);
  return Math.round(Math.random() * expCap);
}

console.log("=== 1. Retry-After + Full Jitter Backoff ===");
console.log("With Retry-After: 2 ->", retryDelayMs(0, "2"), "ms");
for (let attempt = 0; attempt <= 3; attempt++) {
  const samples = [0, 1, 2].map(() => retryDelayMs(attempt));
  console.log(`Attempt ${attempt} (3 callers): ${samples.map((s) => s + "ms").join(" | ")}`);
}

console.log("\n=== 2. Simulated SSE Stream + AbortController Stop ===");
const rawSSEFrames = [
  'data: {"choices":[{"delta":{"content":"Refund "},"finish_reason":null}]}',
  'data: {"choices":[{"delta":{"content":"approved "},"finish_reason":null}]}',
  'data: {"choices":[{"delta":{"content":"for order #42."},"finish_reason":"stop"}]}',
  'data: {"choices":[],"usage":{"prompt_tokens":28,"completion_tokens":6}}',
  'data: [DONE]',
];

const ac = new AbortController();
let assembled = "";
for (const line of rawSSEFrames) {
  if (ac.signal.aborted) break;
  const payload = line.replace(/^data:\s*/, "").trim();
  if (payload === "[DONE]") {
    console.log("Stream closed cleanly with [DONE]");
    break;
  }
  const chunk = JSON.parse(payload);
  const delta = chunk.choices?.[0]?.delta?.content;
  if (delta) {
    assembled += delta;
    console.log("delta:", JSON.stringify(delta));
  }
  if (chunk.usage) {
    console.log("usage:", chunk.usage);
  }
}
console.log("Final text:", assembled);
