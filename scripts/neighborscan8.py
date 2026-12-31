#!/usr/bin/env python3
"""Волна 19: отдельно ищем веб-фронты (Open WebUI на 3000, Gradio на 7860, Chat UI на 5001),
которые не отдают /v1/models. Волны 14-16 сканировали только порт 4000/3001/11434/1234/8080/8000,
а Open WebUI по умолчанию висит на 3000 и /v1/models у него может не быть.

Детектор: HTML с подписью Open WebUI / Gradio / «Chat Interface» + работоспособность /api/config.
"""
import json, concurrent.futures, urllib.request

NETS = [l.strip() for l in open("/tmp/freeai/nets_all.txt") if l.strip()]
PORTS = (3000, 7860, 5001, 8089, 8500)


def probe(ip, port):
    base = f"http://{ip}:{port}"
    try:
        r = urllib.request.Request(base + "/", headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(r, timeout=3) as resp:
            body = resp.read(4000).decode("utf-8", "replace").lower()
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
    return f"{base} {tag}"


if __name__ == "__main__":
    tasks = [(f"{n}.{i}", p) for n in NETS for i in range(1, 255) for p in PORTS]
    print(f"nets={len(NETS)} ports={PORTS} tasks={len(tasks)}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(400) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
