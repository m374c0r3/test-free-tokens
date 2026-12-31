#!/usr/bin/env python3
"""Живая проверка ключей из реестра утечек (data/leak_inventory.json).

Для каждой записи: берём секрет, определяем провайдера по префиксу (или host endpoint),
делаем минимальный запрос с nonce "Reply with exactly: OK-lk<rand>" и фиксируем:
  http, ответ (модель, текст), лимиты/квота (если отдаются заголовками).

Выход: data/leak_verified.json
Запуск: python3 scripts/leak_verify.py [--limit N] [--only-provider google,openai]
"""
import json
import os
import random
import string
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INV = os.path.join(ROOT, "data", "leak_inventory.json")
OUT = os.path.join(ROOT, "data", "leak_verified.json")
NONCE = "OK-lk" + "".join(random.choices(string.ascii_lowercase + string.digits, k=3))

# провайдер -> (url чата, модель по умолчанию, схема авторизации)
PROV = {
    "google": ("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
               "gemini-2.5-flash", "bearer"),
    "openai": ("https://api.openai.com/v1/chat/completions", "gpt-4o-mini", "bearer"),
    "anthropic": ("https://api.anthropic.com/v1/messages", "claude-haiku-4-5", "anthropic"),
    "openrouter": ("https://openrouter.ai/api/v1/chat/completions", "openrouter/free", "bearer"),
    "huggingface": ("https://router.huggingface.co/v1/chat/completions",
                    "meta-llama/Llama-3.1-8B-Instruct", "bearer"),
    "nvidia": ("https://integrate.api.nvidia.com/v1/chat/completions",
               "meta/llama-3.1-8b-instruct", "bearer"),
    "groq": ("https://api.groq.com/openai/v1/chat/completions", "llama-3.1-8b-instant", "bearer"),
    "xai": ("https://api.x.ai/v1/chat/completions", "grok-3-mini", "bearer"),
    "perplexity": ("https://api.perplexity.ai/chat/completions", "sonar", "bearer"),
    "cerebras": ("https://api.cerebras.ai/v1/chat/completions", "llama3.1-8b", "bearer"),
}


def provider_of(secret):
    if secret.startswith("AIza"):
        return "google"
    if secret.startswith("sk-ant-"):
        return "anthropic"
    if secret.startswith("sk-or-v1-"):
        return "openrouter"
    if secret.startswith("hf_"):
        return "huggingface"
    if secret.startswith("nvapi-"):
        return "nvidia"
    if secret.startswith("gsk_"):
        return "groq"
    if secret.startswith("xai-"):
        return "xai"
    if secret.startswith("pplx-"):
        return "perplexity"
    if secret.startswith("csk-"):
        return "cerebras"
    if secret.startswith("sk-proj-") or secret.startswith("sk-svcacct-"):
        return "openai"
    if secret.startswith("sk-") and len(secret) >= 48:
        return "openai"
    return None


def post(url, body, headers, timeout=45):
    cmd = ["curl", "-sS", "-m", str(timeout), "-o", "-", "-w", "\n%{http_code}", "-X", "POST",
           url, "-H", "Content-Type: application/json"]
    for k, v in headers.items():
        cmd += ["-H", f"{k}: {v}"]
    cmd += ["-d", json.dumps(body)]
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    try:
        b, c = r.stdout.rsplit("\n", 1)
        return c.strip(), b
    except Exception:
        return "000", r.stdout


def main():
    inv = json.load(open(INV, encoding="utf-8"))
    limit = None
    only = None
    for a in sys.argv[1:]:
        if a == "--limit":
            limit = int(sys.argv[sys.argv.index(a) + 1])
        if a == "--only-provider":
            only = sys.argv[sys.argv.index(a) + 1].split(",")

    results = []
    tried = 0
    for dev in inv["devices"]:
        if not dev["secrets"]:
            continue
        for s in dev["secrets"]:
            prov = provider_of(s)
            if not prov:
                continue
            if only and prov not in only:
                continue
            if limit and tried >= limit:
                break
            tried += 1
            url, model, wire = PROV[prov]
            if wire == "anthropic":
                body = {"model": model, "max_tokens": 20,
                        "messages": [{"role": "user", "content": f"Reply with exactly: {NONCE}"}]}
                hdrs = {"x-api-key": s, "anthropic-version": "2023-06-01"}
            else:
                body = {"model": model, "max_tokens": 20,
                        "messages": [{"role": "user", "content": f"Reply with exactly: {NONCE}"}]}
                hdrs = {"Authorization": "Bearer " + s}
            code, resp = post(url, body, hdrs)
            ok = NONCE in resp
            snippet = resp[:220].replace("\n", " ")
            results.append({"secret": s, "provider": prov, "host": dev["host"],
                            "http": code, "nonce_ok": ok, "response": snippet,
                            "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
            print(f"{code} {'OK ' if ok else '   '} {prov:14s} {s[:14]}… {dev['host'][:30]:30s} {snippet[:100]}",
                  flush=True)
        if limit and tried >= limit:
            break

    summary = {
        "date": "2026-12-31", "nonce": NONCE, "checked": len(results),
        "alive_nonce": sum(1 for r in results if r["nonce_ok"]),
        "http_200": sum(1 for r in results if r["http"] == "200"),
        "by_provider": {},
        "results": results,
    }
    for r in results:
        p = summary["by_provider"].setdefault(r["provider"], {"checked": 0, "ok": 0})
        p["checked"] += 1
        p["ok"] += 1 if r["nonce_ok"] else 0
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1, ensure_ascii=False)
    print("\n", json.dumps({k: v for k, v in summary.items() if k != "results"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
