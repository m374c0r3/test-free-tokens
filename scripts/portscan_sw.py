#!/usr/bin/env python3
"""Волна 11: 182 хоста из vibheksoni/secrets-wtf (ollama+lmstudio) прогоняем по всем
«не-дефолтным» портам, чтобы найти у них vLLM/LiteLLM/koboldcpp/llama.cpp, а не только 1234/11434.
"""
import json, os, re, sys, urllib.request, urllib.error, concurrent.futures

PORTS = (4000, 5001, 8000, 8001, 8080, 8081, 8082, 8089, 3000, 3001, 7860, 8500,
         9000, 9090, 11434, 1234, 18888, 18789, 5000, 10000)

UA = {"User-Agent": "curl/8", "Content-Type": "application/json"}


def probe(ip, port):
    for scheme in ("http", "https"):
        base = f"{scheme}://{ip}:{port}"
        try:
            r = urllib.request.Request(base + "/v1/models", headers={"User-Agent": "curl/8"})
            with urllib.request.urlopen(r, timeout=5) as resp:
                body = resp.read().decode("utf-8", "replace")
        except Exception:
            continue
        if '"data"' not in body and '"models"' not in body:
            continue
        try:
            d = json.loads(body)
            ids = [x.get("id") or x.get("name") for x in (d.get("data") or d.get("models") or [])
                   if isinstance(x, dict)]
        except Exception:
            ids = []
        out = "no-chat"
        if ids:
            cb = json.dumps({"model": ids[0],
                             "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
                             "max_tokens": 16}).encode()
            creq = urllib.request.Request(base + "/v1/chat/completions", data=cb, headers=UA)
            try:
                with urllib.request.urlopen(creq, timeout=40) as cr:
                    cd = json.loads(cr.read().decode("utf-8", "replace"))
                out = "CHAT200 " + repr(str((cd.get("choices") or [{}])[0].get("message", {}).get("content"))[:40])
            except urllib.error.HTTPError as e:
                out = f"CHAT {e.code} {e.read().decode('utf-8','replace')[:70]!r}"
            except Exception as e:
                out = f"CHAT ERR {str(e)[:50]}"
        return f"{base} models={len(ids)} {ids[:4]} | {out}"
    return None


if __name__ == "__main__":
    ips = [l.strip() for l in open("/tmp/freeai/sw_ips.txt") if l.strip()]
    tasks = [(ip, p) for ip in ips for p in PORTS]
    with concurrent.futures.ThreadPoolExecutor(120) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
