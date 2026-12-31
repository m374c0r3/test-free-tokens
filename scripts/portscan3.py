#!/usr/bin/env python3
"""Волна 9: новые порты (не покрытые portscan/portscan2/deepscan) на всех известных IP
из data/shodan_ips.txt + хостов secrets-wtf (ollama/lmstudio) с портами 11434/1234.
"""
import json, os, urllib.request, urllib.error, concurrent.futures

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ips = [l.strip() for l in open(os.path.join(BASE, 'data', 'shodan_ips.txt')) if l.strip()]

PORTS = (7000, 8003, 8004, 8010, 8020, 8100, 8500, 9002, 9997, 10100, 11000, 20000, 30000,
         6000, 7001, 8188, 8887, 9999, 8070, 8095, 8110, 8777, 12000, 15000, 25000, 3001, 5150)


def probe(ip, port):
    for scheme in ("http", "https"):
        base = f"{scheme}://{ip}:{port}"
        try:
            r = urllib.request.Request(base + "/v1/models", headers={"User-Agent": "curl/8"})
            with urllib.request.urlopen(r, timeout=5) as resp:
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
                    with urllib.request.urlopen(creq, timeout=45) as cr:
                        cd = json.loads(cr.read().decode("utf-8", "replace"))
                    txt = str((cd.get("choices") or [{}])[0].get("message", {}).get("content"))[:50]
                    out = f"CHAT 200 {txt!r}"
                except urllib.error.HTTPError as e:
                    out = f"CHAT {e.code} {e.read().decode('utf-8','replace')[:90]!r}"
                except Exception as e:
                    out = f"CHAT ERR {str(e)[:70]!r}"
            return f"{base}/v1/models models={len(ids)} {ids[:5]} | {out}"
        except Exception:
            continue
    return None


tasks = [(ip, p) for ip in ips for p in PORTS]
with concurrent.futures.ThreadPoolExecutor(120) as ex:
    for r in ex.map(lambda a: probe(*a), tasks):
        if r:
            print(r, flush=True)
