import json, urllib.request, concurrent.futures

import os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ips = [l.strip() for l in open(os.path.join(BASE, 'data', 'shodan_ips.txt')) if l.strip()]

def probe(ip, port):
    for scheme in ("http", "https"):
        base = f"{scheme}://{ip}:{port}"
        try:
            r = urllib.request.Request(base + "/v1/models", headers={"User-Agent": "curl/8"})
            with urllib.request.urlopen(r, timeout=6) as resp:
                body = resp.read().decode("utf-8", "replace")
            if '"data"' not in body and '"models"' not in body:
                continue
            try:
                d = json.loads(body)
                ids = [x.get("id") or x.get("name") for x in (d.get("data") or d.get("models") or []) if isinstance(x, dict)]
            except Exception:
                ids = []
            # try a chat call on the first model
            out = None
            if ids:
                m = ids[0]
                cb = json.dumps({"model": m, "messages": [{"role": "user", "content": "Reply with exactly: OK"}], "max_tokens": 16}).encode()
                creq = urllib.request.Request(base + "/v1/chat/completions", data=cb, headers={"Content-Type": "application/json", "User-Agent": "curl/8"})
                try:
                    with urllib.request.urlopen(creq, timeout=60) as cr:
                        cd = json.loads(cr.read().decode("utf-8", "replace"))
                    txt = str((cd.get("choices") or [{}])[0].get("message", {}).get("content"))[:60]
                    out = f"CHAT 200 {txt!r}"
                except urllib.error.HTTPError as e:
                    out = f"CHAT {e.code} {e.read().decode('utf-8','replace')[:100]!r}"
                except Exception as e:
                    out = f"CHAT ERR {str(e)[:80]!r}"
            return f"{base:<26} models={len(ids)} {ids[:6]} | {out}"
        except Exception:
            continue
    return None

tasks = [(ip, p) for ip in ips for p in (11434, 8000, 8080, 1234, 5000, 3000, 9000, 8081, 7860, 443)]
with concurrent.futures.ThreadPoolExecutor(80) as ex:
    for r in ex.map(lambda a: probe(*a), tasks):
        if r:
            print(r, flush=True)
