#!/usr/bin/env python3
"""Волна 17: у того же LiteLLM-гейта SRI открыты ДОПОЛНИТЕЛЬНЫЕ порты, кроме
3001/4000/8000/8080: 80, 888, 6333, 7860, 8888 (проверено на 192.12.16.1 — все отдают
тот же /v1/models). Сканируем 10 известных /24 SRI по этим портам.
"""
import json, concurrent.futures, urllib.request

NETS = [l.strip() for l in open("/tmp/freeai/sri_nets.txt") if l.strip()]
PORTS = (80, 888, 6333, 7860, 8888)


def probe(ip, port):
    base = f"http://{ip}:{port}"
    try:
        r = urllib.request.Request(base + "/v1/models", headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(r, timeout=3) as resp:
            body = resp.read().decode("utf-8", "replace")
    except Exception:
        return None
    if '"data"' not in body:
        return None
    return f"{base} ok"


if __name__ == "__main__":
    tasks = [(f"{n}.{i}", p) for n in NETS for i in range(1, 255) for p in PORTS]
    print(f"nets={len(NETS)} ports={PORTS} tasks={len(tasks)}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(300) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
