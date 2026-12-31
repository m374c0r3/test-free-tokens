#!/usr/bin/env python3
"""Волна 13: соседи по /24 для ВСЕХ остальных подсетей, где уже известен открытый хост.
Порты — только самые «урожайные»: 11434 (Ollama), 1234 (LM Studio), 8080/8000 (vLLM/llama.cpp).
Пропускаем подсети, уже просканированные в волне 12.
"""
import json, concurrent.futures, urllib.request

DONE = {"157.245.193", "207.148.73", "45.32.114", "51.68.160", "57.129.69"}
PORTS = (11434, 1234, 8080, 8000)


def probe(ip, port):
    base = f"http://{ip}:{port}"
    try:
        r = urllib.request.Request(base + "/v1/models", headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(r, timeout=3) as resp:
            body = resp.read().decode("utf-8", "replace")
    except Exception:
        return None
    if '"data"' not in body and '"models"' not in body:
        return None
    try:
        ids = [m.get("id") for m in json.loads(body).get("data", [])][:4]
    except Exception:
        ids = []
    return f"{base} n={len(ids)} {ids}"


if __name__ == "__main__":
    nets = [l.strip() for l in open("/tmp/freeai/nets_all.txt") if l.strip() and l.strip() not in DONE]
    known = set(l.strip() for l in open("/tmp/freeai/ips_all.txt") if l.strip())
    tasks = [(f"{n}.{i}", p) for n in nets for i in range(1, 255) for p in PORTS]
    tasks = [t for t in tasks if t[0] not in known]
    print(f"nets={len(nets)} tasks={len(tasks)}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(250) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
