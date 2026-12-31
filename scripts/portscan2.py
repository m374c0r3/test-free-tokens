#!/usr/bin/env python3
"""Второй волновой проход: порты, не покрытые scripts/portscan.py и scripts/deepscan.py.

Ищем /v1/models (и /models) на 219 IP из data/shodan_ips.txt по «редким» портам
(5001-5004 koboldcpp, 6006, 7777, 8001/8008, 8082-8090, 10000, 12345, 18789, 18888,
4000, 7861, 8888, 9001, 9090, 11435).
Для каждого ответа делаем живой chat-вызов и печатаем строку как в open_ports.txt.
"""
import json, os, urllib.request, urllib.error, concurrent.futures

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ips = [l.strip() for l in open(os.path.join(BASE, 'data', 'shodan_ips.txt')) if l.strip()]

PORTS = (5001, 5002, 5003, 5004, 6006, 7777, 8001, 8008, 8082, 8083, 8085, 8086, 8087,
         8088, 8089, 8090, 10000, 12345, 18789, 18888, 4000, 7861, 8888, 9001, 9090, 11435)


def probe(ip, port):
    for scheme in ("http", "https"):
        base = f"{scheme}://{ip}:{port}"
        for mpath in ("/v1/models", "/models"):
            try:
                r = urllib.request.Request(base + mpath, headers={"User-Agent": "curl/8"})
                with urllib.request.urlopen(r, timeout=6) as resp:
                    body = resp.read().decode("utf-8", "replace")
                if '"data"' not in body and '"models"' not in body:
                    continue
                try:
                    d = json.loads(body)
                    ids = [x.get("id") or x.get("name") for x in (d.get("data") or d.get("models") or [])
                           if isinstance(x, dict)]
                except Exception:
                    ids = []
                out = None
                if ids:
                    cb = json.dumps({"model": ids[0],
                                     "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
                                     "max_tokens": 16}).encode()
                    creq = urllib.request.Request(base + "/v1/chat/completions", data=cb,
                                                  headers={"Content-Type": "application/json",
                                                           "User-Agent": "curl/8"})
                    try:
                        with urllib.request.urlopen(creq, timeout=60) as cr:
                            cd = json.loads(cr.read().decode("utf-8", "replace"))
                        txt = str((cd.get("choices") or [{}])[0].get("message", {}).get("content"))[:60]
                        out = f"CHAT 200 {txt!r}"
                    except urllib.error.HTTPError as e:
                        out = f"CHAT {e.code} {e.read().decode('utf-8','replace')[:100]!r}"
                    except Exception as e:
                        out = f"CHAT ERR {str(e)[:80]!r}"
                return f"{base + mpath} models={len(ids)} {ids[:6]} | {out}"
            except Exception:
                continue
    return None


tasks = [(ip, p) for ip in ips for p in PORTS]
with concurrent.futures.ThreadPoolExecutor(120) as ex:
    for r in ex.map(lambda a: probe(*a), tasks):
        if r:
            print(r, flush=True)
