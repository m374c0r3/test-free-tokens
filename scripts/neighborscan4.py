#!/usr/bin/env python3
"""Волна 15: новые подсети SRI International (5 шт.), найденные в волне 13/14, по всем
«урожайным» портам: 11434 (Ollama), 1234 (LM Studio), 8080/8000 (vLLM),
3000/3001/4000 (LiteLLM), 5000/5001 (llama.cpp/koboldcpp), 8089/8500/8501.
"""
import json, concurrent.futures, urllib.request

NETS = ["192.12.16", "192.12.198", "192.12.199", "192.12.201", "192.48.80"]
PORTS = (11434, 1234, 8080, 8000, 3000, 3001, 4000, 5000, 5001, 8089, 8500, 8501)


def probe(ip, port):
    base = f"http://{ip}:{port}"
    try:
        r = urllib.request.Request(base + "/v1/models",
                                   headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(r, timeout=3) as resp:
            body = resp.read().decode("utf-8", "replace")
    except Exception:
        return None
    if '"data"' not in body and '"models"' not in body:
        return None
    try:
        ids = [m.get("id") for m in json.loads(body).get("data", [])][:3]
    except Exception:
        ids = []
    return f"{base} n={len(ids)} {ids}"


if __name__ == "__main__":
    tasks = [(f"{n}.{i}", p) for n in NETS for i in range(1, 255) for p in PORTS]
    print(f"nets={len(NETS)} tasks={len(tasks)}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(300) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
