import json, urllib.request, concurrent.futures, sys, re

UA = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

def get(url, timeout=25):
    r = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, repr(e)

def info(base):
    st, body = get(base.rstrip("/") + "/models")
    out = []
    try:
        d = json.loads(body)
        data = d.get("data") or d.get("models") or []
        if isinstance(data, dict):
            data = list(data.values())
        for x in data:
            if not isinstance(x, dict):
                continue
            mid = x.get("id") or x.get("name")
            if not mid:
                continue
            free = bool(re.search(r":free$|/free|-free$|free$|itasks-freemodel|auto", str(mid), re.I))
            pr = x.get("pricing") or {}
            zerop = False
            for k in ("prompt", "completion", "prompt_per_1m", "completion_per_1m", "input", "output"):
                v = pr.get(k)
                if v not in (None, "", "0", 0, "0.0"):
                    try:
                        if float(v) == 0:
                            zerop = True
                    except Exception:
                        pass
            if free or zerop:
                out.append(mid)
    except Exception as e:
        pass
    return base, st, out

if __name__ == "__main__":
    bases = json.load(open(sys.argv[1]))
    with concurrent.futures.ThreadPoolExecutor(10) as ex:
        for base, st, ids in ex.map(info, bases):
            print(f"### {base} HTTP {st} free={len(ids)}")
            if ids:
                print("   ", ", ".join(ids[:40]))
