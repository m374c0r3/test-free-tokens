#!/usr/bin/env python3
"""Волна 10: порт 4891 (GPT4All, из Cisco-статьи про Shodan) + полный обход новых
keyless-хостов, найденных в волнах 7-9 (121.11.248.22, 157.245.193.55, 207.148.73.210,
45.32.114.54, 217.77.11.55, 192.222.55.165, 192.241.250.40, 121.28.167.242, 113.98.53.29).
"""
import json, os, urllib.request, urllib.error, concurrent.futures

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ips = [l.strip() for l in open(os.path.join(BASE, 'data', 'shodan_ips.txt')) if l.strip()]
NEW_HOSTS = ["121.11.248.22", "157.245.193.55", "207.148.73.210", "45.32.114.54", "217.77.11.55",
             "192.222.55.165", "192.241.250.40", "121.28.167.242", "113.98.53.29"]
PORTS_4891 = (4891,)
PORTS_EXTRA = (11434, 1234, 8080, 8000, 4000, 3001, 5001, 8090, 8888, 18789, 3000, 8500, 9000, 9090)
ALL_PORTS = PORTS_4891 + PORTS_EXTRA


def probe(ip, port):
    for scheme in ("http", "https"):
        base = f"{scheme}://{ip}:{port}"
        for path in ("/v1/models", "/api/v1/models", "/models"):
            try:
                r = urllib.request.Request(base + path, headers={"User-Agent": "curl/8"})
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
                        out = f"CHAT {e.code} {e.read().decode('utf-8','replace')[:80]!r}"
                    except Exception as e:
                        out = f"CHAT ERR {str(e)[:60]!r}"
                return f"{base}{path} models={len(ids)} {ids[:5]} | {out}"
            except Exception:
                continue
    return None


tasks = [(ip, 4891) for ip in ips] + [(h, p) for h in NEW_HOSTS for p in PORTS_EXTRA]
with concurrent.futures.ThreadPoolExecutor(100) as ex:
    for r in ex.map(lambda a: probe(*a), tasks):
        if r:
            print(r, flush=True)
