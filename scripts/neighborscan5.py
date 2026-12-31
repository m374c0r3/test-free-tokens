#!/usr/bin/env python3
"""Волна 16: расширение пула SRI за пределы найденных /24 — вся /16 192.12.0.0/16 и
192.48.0.0/16 по «дешёвым» портам 4000 и 3001 (там сидит LiteLLM).
Таймаут 2 с, 400 потоков. Уже известные хосты пропускаем.
"""
import json, concurrent.futures, urllib.request

PORTS = (4000, 3001)
SUPERNETS = ("192.12", "192.48")


def probe(ip, port):
    base = f"http://{ip}:{port}"
    try:
        r = urllib.request.Request(base + "/v1/models", headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(r, timeout=2) as resp:
            body = resp.read().decode("utf-8", "replace")
    except Exception:
        return None
    if '"data"' not in body:
        return None
    try:
        ids = [m.get("id") for m in json.loads(body).get("data", [])][:2]
    except Exception:
        ids = []
    return f"{base} n={len(ids)} {ids}"


if __name__ == "__main__":
    known = set(l.strip() for l in open("/home/iddqd/data/test-free-tokens/data/sri_alive_endpoints.txt"))
    known_hosts = set(h.rsplit(":", 1)[0] for h in known)
    tasks = [
        (f"{sn}.{c}.{i}", p)
        for sn in SUPERNETS for c in range(256) for i in range(1, 255) for p in PORTS
    ]
    tasks = [t for t in tasks if t[0] not in known_hosts]
    print(f"supernets={SUPERNETS} tasks={len(tasks)}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(400) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
