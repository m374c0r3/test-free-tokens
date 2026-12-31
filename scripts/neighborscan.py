#!/usr/bin/env python3
"""Волна 12: соседи по /24 у хостов с «полным стеком» (DigitalOcean/Vultr SG, OVH DE).
Если хост-владелец поднял пул на одном IP, та же подсеть часто содержит и другие.
Порты — только те, что дали чат-200 у эталона.
"""
import json, sys, urllib.request, urllib.error, concurrent.futures

NETS = ["157.245.193", "207.148.73", "45.32.114", "51.68.160", "57.129.69"]
PORTS = (4000, 3000, 3001, 5001, 8000, 8080, 1234, 11434, 8500, 5000)


def probe(ip, port):
    base = f"http://{ip}:{port}"
    try:
        r = urllib.request.Request(base + "/v1/models", headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(r, timeout=4) as resp:
            body = resp.read().decode("utf-8", "replace")
    except Exception:
        return None
    if '"data"' not in body and '"models"' not in body:
        return None
    try:
        ids = [m.get("id") for m in json.loads(body).get("data", [])][:6]
    except Exception:
        ids = []
    return f"{base}/v1/models n={len(ids)} {ids}"


if __name__ == "__main__":
    tasks = [(f"{net}.{i}", p) for net in NETS for i in range(1, 255) for p in PORTS]
    with concurrent.futures.ThreadPoolExecutor(200) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
