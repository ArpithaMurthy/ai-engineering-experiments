"""One OpenAI-compatible client works for Ollama, vLLM, and cloud APIs.
Install: pip install openai
Run with Ollama running: python 08-local-inference/ollama_and_vllm_demo.py
"""

import os
from openai import OpenAI

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("LLM_API_KEY", "ollama"),
)

model = os.getenv("LLM_MODEL", "llama3.2:3b")

resp = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": "Answer in one short sentence."},
        {"role": "user", "content": "Why does vLLM use PagedAttention?"},
    ],
    max_tokens=100,
)

print("Reply:", resp.choices[0].message.content)
print("Finish reason:", resp.choices[0].finish_reason)
