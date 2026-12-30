// Real live SSE streaming call with AbortController + 8s per-chunk idle timeout.
// Works with Ollama (free local), OpenAI, or Gemini OpenAI-compatible APIs!
// Run: LLM_BASE_URL=http://localhost:11434/v1 LLM_API_KEY=ollama LLM_MODEL=llama3.2:3b node 06-llm-apis-streaming/live_streaming_abort.mjs

const BASE_URL = (process.env.LLM_BASE_URL || "http://localhost:11434/v1").replace(/\/$/, "");
const API_KEY = process.env.LLM_API_KEY || "ollama";
const MODEL = process.env.LLM_MODEL || "llama3.2:3b";

function retryDelayMs(attempt, retryAfterHeader = null, baseMs = 1000, capMs = 16000) {
  if (retryAfterHeader != null) return Number(retryAfterHeader) * 1000;
  return Math.round(Math.random() * Math.min(capMs, baseMs * 2 ** attempt));
}

async function fetchWithRetry(url, init, maxRetries = 2) {
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    const res = await fetch(url, init);
    if (res.ok) return res;
    if (![408, 429, 500, 502, 503, 504].includes(res.status) || attempt === maxRetries) {
      throw new Error(`HTTP ${res.status}: ${await res.text()}`);
    }
    const wait = retryDelayMs(attempt, res.headers.get("retry-after"));
    console.warn(`Transient HTTP ${res.status} — retrying in ${wait}ms...`);
    await new Promise((r) => setTimeout(r, wait));
  }
}

async function streamLiveReply() {
  const ac = new AbortController();
  let idleTimer = setTimeout(() => ac.abort("idle_timeout"), 8000);
  const start = Date.now();
  let firstTokenMs = null;

  try {
    const res = await fetchWithRetry(`${BASE_URL}/chat/completions`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${API_KEY}`,
      },
      body: JSON.stringify({
        model: MODEL,
        stream: true,
        stream_options: { include_usage: true },
        max_completion_tokens: 200,
        messages: [
          { role: "system", content: "Answer concisely in 2 sentences." },
          { role: "user", content: "Why is SSE streaming better than waiting for a full reply?" },
        ],
      }),
      signal: ac.signal,
    });

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      clearTimeout(idleTimer);
      idleTimer = setTimeout(() => ac.abort("idle_timeout"), 8000);

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() || "";

      for (const line of lines) {
        if (!line.startsWith("data:")) continue;
        const data = line.slice(5).trim();
        if (data === "[DONE]") {
          console.log(`\n\n[DONE] TTFT=${firstTokenMs}ms | total=${Date.now() - start}ms`);
          return;
        }
        const chunk = JSON.parse(data);
        const delta = chunk.choices?.[0]?.delta?.content;
        if (delta) {
          if (firstTokenMs === null) firstTokenMs = Date.now() - start;
          process.stdout.write(delta);
        }
        if (chunk.usage) {
          console.log(`\n[usage] prompt=${chunk.usage.prompt_tokens}, completion=${chunk.usage.completion_tokens}`);
        }
      }
    }
  } catch (err) {
    if (ac.signal.reason === "user_stop") {
      console.log("\n[Cancelled cleanly by user]");
      return;
    }
    throw err;
  } finally {
    clearTimeout(idleTimer);
  }
}

streamLiveReply();
