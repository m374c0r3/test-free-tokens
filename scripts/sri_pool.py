#!/usr/bin/env python3
"""Клиент к пулу SRI International (data/sri_alive_endpoints.txt, 20 101 проверенный адрес).

Пул: 10 подсетей 192.12.* / 192.48.80, порты 3001/4000/8000/8080 (HTTP), 80/888/6333/7860/8888 (HTTP),
443/8443 (HTTPS с самоподписанным сертификатом). На каждом — LiteLLM-гейт с 16 моделями
(claude-opus-4-8, claude-sonnet-4-5, gemini-2.5-pro, gpt-4o, gpt-4o-mini, gpt-5.2, gpt-5.2-pro,
gpt-3.5-turbo, llama-3.1-8b, ollama/llama3, azure/*, bedrock/*, anthropic.*).

Скрипт берёт случайный живой адрес и делает запрос; при 5xx/таймауте идёт к следующему.

Запуск:
    python3 scripts/sri_pool.py "Reply with exactly: OK"            # модель gpt-4o-mini
    python3 scripts/sri_pool.py "hi" claude-opus-4-8
"""
import json, random, ssl, sys, urllib.error, urllib.request

POOL = "/home/iddqd/data/test-free-tokens/data/sri_alive_endpoints.txt"
HTTPS_PORTS = {"443", "8443"}
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def _url(hp, path="/v1/chat/completions"):
    scheme = "https" if hp.rsplit(":", 1)[1] in HTTPS_PORTS else "http"
    return f"{scheme}://{hp}{path}"


def ask(prompt, model="gpt-4o-mini", tries=8, max_tokens=80, timeout=40):
    hosts = [h for h in open(POOL).read().split() if h]
    random.shuffle(hosts)
    last = None
    for hp in hosts[:tries]:
        url = _url(hp)
        body = json.dumps({"model": model,
                           "messages": [{"role": "user", "content": prompt}],
                           "max_tokens": max_tokens}).encode()
        req = urllib.request.Request(url, data=body,
                                     headers={"Content-Type": "application/json"},
                                     method="POST")
        kw = {"timeout": timeout}
        if url.startswith("https"):
            kw["context"] = CTX
        try:
            with urllib.request.urlopen(req, **kw) as r:
                d = json.loads(r.read().decode("utf-8", "replace"))
            txt = (d.get("choices") or [{}])[0].get("message", {}).get("content") or ""
            return hp, model, txt
        except Exception as e:  # noqa: BLE001 — идём к следующему хосту
            last = f"{hp}: {e!r}"[:120]
    raise RuntimeError(f"все {tries} попыток не удались, последняя: {last}")


if __name__ == "__main__":
    prompt = sys.argv[1] if len(sys.argv) > 1 else "Reply with exactly: OK"
    model = sys.argv[2] if len(sys.argv) > 2 else "gpt-4o-mini"
    hp, model, txt = ask(prompt, model)
    print(f"[{hp}] {model}: {txt[:200]}")
