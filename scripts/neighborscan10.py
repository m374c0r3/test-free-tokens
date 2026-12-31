#!/usr/bin/env python3
"""Волна 22: сплошной поиск keyless-инференса (vLLM/LM Studio/Ollama/LiteLLM) по всем 93 /24
из nets_all.txt на портах 8000/8080/1234/11434/4000 — с проверкой /v1/models и чата.

Волна 13 уже смотрела эти /24 на 8 портах, но детектор был слабее (только «живые» строки).
Здесь — обязательная проверка chat с nonce, чтобы отсеять заглушки.

Выход: /tmp/freeai/pscan_wave22.txt (строки: "ip:port model=.. OK/..")
"""
import concurrent.futures as cf
import json
import os
import subprocess
import random
import string

NETS = "/tmp/freeai/nets_all.txt"
PORTS = (8000, 8080, 1234, 11434, 4000)
NONCE = "OK-w22" + "".join(random.choices(string.ascii_lowercase + string.digits, k=2))


def curl(url, timeout=6, method="GET", payload=None):
    cmd = ["curl", "-sS", "-m", str(timeout), "-o", "-", "-w", "\n%{http_code}"]
    if method == "POST":
        cmd += ["-X", "POST", "-H", "Content-Type: application/json", "-d", payload]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    try:
        body, code = r.stdout.rsplit("\n", 1)
    except Exception:
        return "", "000"
    return body, code.strip()


def probe(ip, port):
    base = f"http://{ip}:{port}"
    body, code = curl(base + "/v1/models", timeout=5)
    ids = []
    if code == "200":
        try:
            ids = [m.get("id") for m in json.loads(body).get("data", [])]
        except Exception:
            try:
                ids = [m.get("name") for m in json.loads(body).get("models", [])]
            except Exception:
                ids = []
    if not ids:
        return None
    mdl = ids[0]
    payload = json.dumps({"model": mdl, "max_tokens": 16,
                          "messages": [{"role": "user", "content": f"Reply with exactly: {NONCE}"}]})
    cb, cc = curl(base + "/v1/chat/completions", timeout=45, method="POST", payload=payload)
    ok = NONCE in cb
    return f"{base} n={len(ids)} first={mdl!r} chat={cc} nonce={'YES' if ok else 'no'} sample={cb[:120]!r}"


if __name__ == "__main__":
    nets = [l.strip() for l in open(NETS) if l.strip()]
    tasks = [(f"{n}.{i}", p) for n in nets for i in range(1, 255) for p in PORTS]
    print(f"nonce={NONCE} nets={len(nets)} ports={PORTS} tasks={len(tasks)}", flush=True)
    with cf.ThreadPoolExecutor(300) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
