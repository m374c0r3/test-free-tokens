#!/usr/bin/env python3
"""Волна 20: ищем веб-фронты Open WebUI / Gradio в подсетях /24 из secrets-wtf (182 хоста),
которые ещё не сканировались HTML-детектором (волна 19 шла только по nets_all).

Порты 3000 (Open WebUI), 7860 (Gradio), 5001 (Chat UI). Детектор по HTML + /api/config.
"""
import json, concurrent.futures, urllib.request, os

HOSTS = "/home/iddqd/data/test-free-tokens/data/hosts_secrets-wtf.txt"
PORTS = (3000, 7860, 5001)


def probe(ip, port):
    base = f"http://{ip}:{port}"
    try:
        r = urllib.request.Request(base + "/", headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(r, timeout=3) as resp:
            body = resp.read(2000).decode("utf-8", "replace").lower()
    except Exception:
        return None
    tag = None
    if "open webui" in body or "open-webui" in body:
        tag = "open-webui"
    elif "gradio" in body:
        tag = "gradio"
    elif "chat interface" in body:
        tag = "chat-ui"
    if not tag:
        return None
    auth = ""
    if tag == "open-webui":
        try:
            r2 = urllib.request.Request(base + "/api/config", headers={"User-Agent": "curl/8"})
            with urllib.request.urlopen(r2, timeout=3) as resp2:
                cfg = json.loads(resp2.read().decode("utf-8", "replace"))
            auth = f" auth={cfg.get('auth')} ver={cfg.get('version')}"
        except Exception:
            auth = " cfg=err"
    return f"{base} {tag}{auth}"


if __name__ == "__main__":
    nets = [l.strip() for l in open("/tmp/freeai/nets_sw.txt") if l.strip()]
    tasks = [(f"{n}.{i}", p) for n in nets for i in range(1, 255) for p in PORTS]
    print(f"nets={len(nets)} ports={PORTS} tasks={len(tasks)}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(400) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
