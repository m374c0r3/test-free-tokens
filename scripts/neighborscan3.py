#!/usr/bin/env python3
"""Волна 14: соседи по /24 для тех же подсетей, но по «экзотическим» портам
LiteLLM (3000/3001/4000), llama.cpp/GPT4All (5000/5001), кастомным (8089/8500/8501).
Волна 13 уже прошла 11434/1234/8080/8000 — эти не дублируем.
"""
import json, concurrent.futures, urllib.request

DONE = {"157.245.193", "207.148.73", "45.32.114", "51.68.160", "57.129.69"}
PORTS = (3000, 3001, 4000, 5000, 5001, 8089, 8500, 8501)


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
    print(f"nets={len(nets)} ports={PORTS} tasks={len(tasks)}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(300) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
