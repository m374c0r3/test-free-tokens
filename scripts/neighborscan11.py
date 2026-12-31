#!/usr/bin/env python3
"""Волна 23: сплошной скан 5 «богатых» /24 (по 2+ keyless-хоста в каждой) по 20 портам.

Сети: 157.245.193, 207.148.73, 45.32.114, 93.81.254, 217.77.11
Порты: 80,443,1234,3000,3001,4000,5000,5001,6333,7860,8000,8001,8080,8081,8090,8500,8888,11434,20128,50051

Детекторы: /api/config (Open WebUI), /v1/models (OpenAI 200 + список моделей).
Для /v1/models с непустым списком — чат с nonce.

Выход: stdout (строки) -> data/pscan_wave23.txt
"""
import concurrent.futures as cf
import json
import random
import string
import subprocess

NETS = ["157.245.193", "207.148.73", "45.32.114", "93.81.254", "217.77.11"]
PORTS = (80, 443, 1234, 3000, 3001, 4000, 5000, 5001, 6333, 7860, 8000, 8001,
         8080, 8081, 8090, 8500, 8888, 11434, 20128, 50051)
NONCE = "OK-w23" + "".join(random.choices(string.ascii_lowercase + string.digits, k=3))


def curl(url, timeout=8):
    r = subprocess.run(["curl", "-sS", "-k", "-m", str(timeout), "-o", "-", "-w", "\n%{http_code}", url],
                       capture_output=True, text=True, errors="replace")
    try:
        body, code = r.stdout.rsplit("\n", 1)
    except Exception:
        return "", "000"
    return body, code.strip()


def probe(ip, port):
    snap = [f"{ip}:{port}"]
    https = port in (443, 8443)
    base = f"{'https' if https else 'http'}://{ip}:{port}"
    body, code = curl(base + "/api/config", timeout=5)
    if code == "200" and '"Open WebUI"' in body:
        auth = '"auth":false' in body.replace(" ", "") or '"auth": false' in body
        snap.append(f"OWUI {body[:90]} auth_free={auth}")
        return " ".join(snap)
    body, code = curl(base + "/v1/models", timeout=6)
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
    snap.append(f"models n={len(ids)} first={ids[0]!r}")
    payload = json.dumps({"model": ids[0], "max_tokens": 16,
                          "messages": [{"role": "user", "content": f"Reply with exactly: {NONCE}"}]})
    r = subprocess.run(["curl", "-sS", "-k", "-m", "50", "-o", "-", "-w", "\n%{http_code}", "-X", "POST",
                        base + "/v1/chat/completions", "-H", "Content-Type: application/json", "-d", payload],
                       capture_output=True, text=True, errors="replace")
    try:
        cb, cc = r.stdout.rsplit("\n", 1)
    except Exception:
        cb, cc = r.stdout, "000"
    snap.append(f"chat={cc.strip()} nonce={'YES' if NONCE in cb else 'no'}")
    return " ".join(snap)


if __name__ == "__main__":
    tasks = [(f"{n}.{i}", p) for n in NETS for i in range(1, 255) for p in PORTS]
    print(f"nonce={NONCE} nets={NETS} ports={PORTS} tasks={len(tasks)}", flush=True)
    with cf.ThreadPoolExecutor(300) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
