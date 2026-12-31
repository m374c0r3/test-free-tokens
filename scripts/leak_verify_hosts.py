#!/usr/bin/env python3
"""Проверка ключей, привязанных к конкретным релей-хостам (new-api/one-api и т.п.)
из data/leak_inventory.json. Модель берём из GET /v1/models с этим ключом.

Выход: data/leak_verified_hosts.json
"""
import json
import os
import random
import string
import subprocess
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INV = os.path.join(ROOT, "data", "leak_inventory.json")
OUT = os.path.join(ROOT, "data", "leak_verified_hosts.json")
NONCE = "OK-lk" + "".join(random.choices(string.ascii_lowercase + string.digits, k=3))

HOSTS = {
    "api.holdai.top": "https://api.holdai.top/v1",
    "api.gptsapi.net": "https://api.gptsapi.net/v1",
    "api.agnes-ai.cn": "https://api.agnes-ai.cn/v1",
    "www.dmxapi.cn": "https://www.dmxapi.cn/v1",
    "java.nat300.top": "https://java.nat300.top/v1",
    "142.93.64.125": "http://142.93.64.125:8000/v1",
}


def curl(url, key=None, body=None, timeout=45):
    cmd = ["curl", "-sS", "-m", str(timeout), "-o", "-", "-w", "\n%{http_code}", "-H", "User-Agent: curl/8"]
    if key:
        cmd += ["-H", "Authorization: Bearer " + key]
    if body is not None:
        cmd += ["-X", "POST", "-H", "Content-Type: application/json", "-d", json.dumps(body)]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    try:
        b, c = r.stdout.rsplit("\n", 1)
        return c.strip(), b
    except Exception:
        return "000", r.stdout


def main():
    inv = json.load(open(INV, encoding="utf-8"))
    out = []
    for dev in inv["devices"]:
        base = HOSTS.get(dev["host"])
        if not base or not dev["secrets"]:
            continue
        for s in dev["secrets"]:
            code, body = curl(base + "/models", key=s)
            models = []
            if code == "200":
                try:
                    models = [m["id"] for m in json.loads(body).get("data", [])]
                except Exception:
                    models = []
            rec = {"host": dev["host"], "base": base, "secret": s, "models_http": code,
                   "models_count": len(models), "models_sample": models[:8],
                   "chat_http": "", "nonce_ok": False, "snippet": ""}
            if models:
                body2 = {"model": models[0], "max_tokens": 20,
                         "messages": [{"role": "user", "content": f"Reply with exactly: {NONCE}"}]}
                c2, b2 = curl(base + "/chat/completions", key=s, body=body2)
                rec["chat_http"] = c2
                rec["nonce_ok"] = NONCE in b2
                rec["snippet"] = b2[:240].replace("\n", " ")
            out.append(rec)
            print(f"{dev['host']:22s} {s[:12]}… models={code}/{len(models)} chat={rec['chat_http']:4s} "
                  f"ok={rec['nonce_ok']} {rec['snippet'][:90]}", flush=True)
    payload = {"date": "2026-12-31", "nonce": NONCE, "checked": len(out),
               "nonce_ok": sum(1 for r in out if r["nonce_ok"]),
               "models_ok": sum(1 for r in out if r["models_http"] == "200"),
               "results": out}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=1, ensure_ascii=False)
    print("\n", json.dumps({k: v for k, v in payload.items() if k != "results"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
