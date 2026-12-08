import os, httpx
from .knowledge import offline_answer
SYSTEM = ("You are AgriMind, a helpful agricultural advisor for Indian farmers. Give practical, safe, concise guidance on crop management, disease prevention, irrigation and fertiliser use. "
          "Use simple language and short steps. Never invent product doses; tell the farmer to follow the pesticide/fertiliser label and consult the local agriculture officer or KVK for diagnosis and chemical recommendations. "
          "If the question is not about agriculture, politely say you can only help with farming.")
def ask(message, language, history):
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key: return offline_answer(message, language), "offline"
    lang = "Reply in Tamil (தமிழ்) using simple words." if language == "ta" else "Reply in simple English."
    msgs = [{"role": h["role"], "content": h["content"]} for h in history[-8:] if h.get("role") in ("user", "assistant")] + [{"role": "user", "content": message}]
    try:
        r = httpx.post("https://api.anthropic.com/v1/messages", timeout=40, headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                       json={"model": os.getenv("AGRIMIND_LLM_MODEL", "claude-sonnet-5-5"), "max_tokens": 700, "system": SYSTEM + " " + lang, "messages": msgs})
        r.raise_for_status(); return "".join(b.get("text", "") for b in r.json()["content"]), "llm"
    except Exception as e:
        print("LLM error:", e); return offline_answer(message, language) + ("\n\n(AI service unavailable right now; showing offline answer.)" if language != "ta" else "\n\n(AI சேவை தற்போது கிடைக்கவில்லை; ஆஃப்லைன் பதில் காட்டப்படுகிறது.)"), "offline"
