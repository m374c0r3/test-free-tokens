#!/usr/bin/env python3
"""Волна 18: у гейта SRI открыт ещё и HTTPS (443/8443 — проверил на 192.12.16.1:
тот же /v1/models, сертификат самоподписанный). Сканируем 10 известных /24 по 443 и 8443.
"""
import ssl, json, concurrent.futures, urllib.request

NETS = [l.strip() for l in open("/tmp/freeai/sri_nets.txt") if l.strip()]
PORTS = (443, 8443)
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def probe(ip, port):
    base = f"https://{ip}:{port}"
    try:
        r = urllib.request.Request(base + "/v1/models", headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(r, timeout=3, context=CTX) as resp:
            body = resp.read().decode("utf-8", "replace")
    except Exception:
        return None
    if '"data"' not in body:
        return None
    return f"{base} ok"


if __name__ == "__main__":
    tasks = [(f"{n}.{i}", p) for n in NETS for i in range(1, 255) for p in PORTS]
    print(f"nets={len(NETS)} ports={PORTS} tasks={len(tasks)}", flush=True)
    with concurrent.futures.ThreadPoolExecutor(300) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(r, flush=True)
