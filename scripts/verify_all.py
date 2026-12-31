#!/usr/bin/env python3
"""Живая проверка всех подтверждённых keyless-маршрутов.

Запуск:  python3 scripts/verify_all.py [--hosts]
Каждый маршрут проверяется запросом POST /v1/chat/completions
с промптом "Reply with exactly: OK", max_tokens 20-40, БЕЗ ключей
(кроме FLOPMesh, где ключ минтится на лету через POST /v1/free/keys).
"""
import json, sys, time, urllib.request, urllib.error

UA = {"User-Agent": "curl/8", "Content-Type": "application/json"}

import ssl

_INSECURE = ssl.create_default_context()
_INSECURE.check_hostname = False
_INSECURE.verify_mode = ssl.CERT_NONE

def post(url, body, headers=None, timeout=60, insecure=False):
    h = dict(UA); h.update(headers or {})
    r = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h, method="POST")
    ctx = _INSECURE if (insecure or url.startswith("https://192.12.") or url.startswith("https://192.48.")) else None
    try:
        with urllib.request.urlopen(r, timeout=timeout, context=ctx) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, repr(e)

def ok_text(body):
    try:
        j = json.loads(body)
        c = (j.get("choices") or [{}])[0].get("message", {}).get("content")
        return (c or "").strip()[:40]
    except Exception:
        return body.strip()[:40]

ROUTES = [
    # id, url, model, extra headers
    ("kilo-gateway", "https://ai-gateway.kilo.ai/api/v1/chat/completions", "kilo-auto/free", {}),
    ("kilo-router", "https://api.kilo.ai/api/gateway/chat/completions", "kilo-auto/free", {}),
    ("blockrun", "https://blockrun.ai/api/v1/chat/completions", "nvidia/nemotron-3.5-bolt", {}),
    ("ovh", "https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions", "gpt-oss-20b", {}),
    ("aihorde", "https://oai.aihorde.net/v1/chat/completions", "Qwen/Qwen3.8-Flash-Next", {"Authorization": "Bearer 0000000000"}),
    ("pollinations", "https://text.pollinations.ai/openai", "openai-fast", {}),
    ("freellmapi-freeai", "https://api.free.ai/v1/chat/completions", "mistral", {}),
    ("flm", "https://flm.stonech.at/v1/chat/completions", "auto", {}),
    ("apisfreellm", "https://api.apisfreellm.com/v1/chat/completions", "free-ai", {}),
    ("omni-hub", "https://omni-hub-api.vercel.app/v1/chat/completions", "llama3.1-8B", {}),
    ("murakumo", "https://api.murakumo.cloud/v1/chat/completions", "qwen4-35b-a3b", {}),
    ("jarvisclaw", "https://api.jarvisclaw.ai/v1/chat/completions", "auto/free", {}),
    ("vllm-host-151", "http://151.185.34.107:8080/v1/chat/completions", "Qwen/Qwen4-35B-A3B-FP8", {}),
    ("llamacpp-141", "http://141.148.58.13:8080/v1/chat/completions", "unsloth/Qwen3.5-0.8B-GGUF:Q4_K_M", {}),
    ("llamacpp-72", "http://72.210.35.241:8080/v1/chat/completions", "llama-3.1-8b-instruct", {}),
    ("koboldcpp-108", "http://108.181.152.142:5001/v1/chat/completions", "koboldcpp/TheDrummer_Cydonia-24B-v4.3-Q4_K_M", {}),
    ("litellm-192", "http://192.12.16.116:8000/v1/chat/completions", "gpt-5.2-pro", {}),
    ("ollama-95", "http://95.216.194.135:11434/v1/chat/completions", "gpt-oss:20b", {}),
    ("litellm-157", "http://157.245.193.55:4000/v1/chat/completions", "gpt-6.2-astra", {}),
    ("litellm-207", "http://207.148.73.210:4000/v1/chat/completions", "gpt-6-sol", {}),
    ("litellm-45", "http://45.32.114.54:4000/v1/chat/completions", "gpt-5.6-sol", {}),
    ("vllm-121", "http://121.28.167.242:8089/v1/chat/completions", "models\\Qwen4-35B-A3B-Uncensored-AD-IQ4_XS-00001-of-00002.gguf", {}),
    ("llamacpp-121-8500", "http://121.11.248.22:8500/v1/chat/completions", "DeepSeek-V4-Flash-0731", {}),
    ("lfm25-192-8095", "http://192.222.55.165:8095/v1/chat/completions", "mobile-intent-router-lfm25.gguf", {}),
    ("ollama-217", "http://217.77.11.55:11434/v1/chat/completions", "llama3.1:8b", {}),
    ("gpt4o-157-8080", "http://157.245.193.55:8080/v1/chat/completions", "gpt-4o", {}),
    ("vllm-157-8000", "http://157.245.193.55:8000/v1/chat/completions", "Qwen/Qwen3-32B-FP8", {}),
    ("ollama-157", "http://157.245.193.55:11434/v1/chat/completions", "llama3:8b", {}),
    ("ollama-207", "http://207.148.73.210:11434/v1/chat/completions", "llama3.3:70b", {}),
    ("ollama-45", "http://45.32.114.54:11434/v1/chat/completions", "dolphin-mixtral:8x7b", {}),
    ("litellm-157-3000", "http://157.245.193.55:3000/v1/chat/completions", "gpt-6.2-astra", {}),
    ("zerovai", "https://0vai.vercel.app/api/v1/chat/completions", "void-v1-flash", {}),
    ("grexlabs", "https://www.grexlabs.in/api/v1/chat/completions", "auto:free",
     {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36",
      "Accept": "*/*", "Accept-Language": "en-US,en;q=0.9",
      "Origin": "https://www.grexlabs.in", "Referer": "https://www.grexlabs.in/free-anonymous-api"}),
    ("keysapiai", "https://api.keysapiaifree.com/v1/chat/completions", "free-ai", {}),
    ("apiaifree", "https://api.apiaifree.com/v1/chat/completions", "free-ai", {}),
    ("apillmfree", "https://api.apillmfree.com/v1/chat/completions", "free-ai", {}),
    ("ollama-148-158", "http://148.230.113.158:11434/v1/chat/completions", "ministral-3:3b", {}),
    ("ollama-148-126-77", "http://148.230.126.77:11434/v1/chat/completions", "mistral:latest", {}),
    ("ollama-168-76-73", "http://168.231.76.73:11434/v1/chat/completions", "qwen2.5:3b", {}),
    ("ollama-157-221", "http://157.245.193.221:11434/v1/chat/completions", "qwen2.5:7b-instruct", {}),
    ("ollama-148-42", "http://148.230.113.42:11434/v1/chat/completions", "probe5:latest", {}),
    ("blockrun-ultra", "https://blockrun.ai/api/v1/chat/completions", "nvidia/nemotron-3-ultra-550b", {}),
    ("blockrun-minimax", "https://blockrun.ai/api/v1/chat/completions", "nvidia/minimax-m3.1-flash", {}),
    ("sri-4000", "http://192.12.16.1:4000/v1/chat/completions", "gpt-4o-mini", {}),
    ("sri-3001", "http://192.48.80.99:3001/v1/chat/completions", "claude-opus-4-8", {}),
    ("sri-8000", "http://192.12.198.5:8000/v1/chat/completions", "gpt-5.2-pro", {}),
    ("sri-8080", "http://192.12.199.5:8080/v1/chat/completions", "gemini-2.5-pro", {}),
    ("sri-6333", "http://192.12.16.100:6333/v1/chat/completions", "gpt-4o-mini", {}),
    ("sri-7860", "http://192.12.16.100:7860/v1/chat/completions", "claude-opus-4-8", {}),
    ("sri-8888", "http://192.12.16.100:8888/v1/chat/completions", "azure/gpt-5.5", {}),
    ("sri-80", "http://192.12.16.100:80/v1/chat/completions", "llama-3.1-8b", {}),
    ("sri-888", "http://192.12.16.100:888/v1/chat/completions", "gpt-3.5-turbo", {}),
    ("sri-443", "https://192.12.16.100:443/v1/chat/completions", "gpt-4o", {}),
    ("sri-8443", "https://192.12.16.100:8443/v1/chat/completions", "claude-sonnet-4-5", {}),
    ("ollama-157-221", "http://157.245.193.221:11434/v1/chat/completions", "qwen2.5:7b-instruct", {}),
    ("owui-157", "http://157.245.193.55:3000/api/chat/completions", "claude-opus-5-5", {}),
    ("owui-207", "http://207.148.73.210:3000/api/chat/completions", "gemini-4-neon", {}),
    ("owui-45", "http://45.32.114.54:3000/api/chat/completions", "grok-4.7", {}),
]

def flopmesh():
    code, body = post("https://flopmesh.com/v1/free/keys", {})
    if code not in (200, 201):
        return code, body[:120]
    key = json.loads(body)["api_key"]
    c, b = post("https://flopmesh.com/v1/chat/completions",
                {"model": "qwen/qwen3-14b",
                 "messages": [{"role": "user", "content": "Reply with exactly: OK"}], "max_tokens": 20},
                {"Authorization": "Bearer " + key})
    return c, ok_text(b)

def hopexai():
    import urllib.request
    code, body = post("https://hopexfreeai.vercel.app/api/keys", {})
    if code not in (200, 201):
        return code, body[:120]
    try:
        key = json.loads(body)["api_key"]
    except Exception:
        return code, body[:120]
    c, b = post("https://hopexfreeai.vercel.app/v1/chat/completions",
                {"model": "hopexai",
                 "messages": [{"role": "user", "content": "Reply with exactly: OK"}], "max_tokens": 120},
                {"Authorization": "Bearer " + key}, timeout=90)
    return c, ok_text(b)

def main():
    rows = []
    for rid, url, model, hdrs in ROUTES:
        t0 = time.time()
        mt = 300 if rid == "zerovai" else (60 if rid == "grexlabs" else 20)  # reasoning/флор: нужен бюджет
        code, body = post(url, {"model": model,
                                "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
                                "max_tokens": mt}, hdrs, timeout=90)
        rows.append((rid, code, round(time.time() - t0, 1), ok_text(body)))
        print(f"{rid:<18} {code:<4} {rows[-1][2]:>5}s  {rows[-1][3]}", flush=True)
        time.sleep(1)
    c, t = flopmesh()
    rows.append(("flopmesh-mint", c, 0, t))
    print(f"{'flopmesh-mint':<18} {c:<4}        {t}")
    c, t = hopexai()
    rows.append(("hopexai-mint", c, 0, t))
    print(f"{'hopexai-mint':<18} {c:<4}        {t}")
    good = sum(1 for r in rows if r[1] == 200)
    print(f"\nИТОГО: {good}/{len(rows)} отвечают 200")

if __name__ == "__main__":
    main()
