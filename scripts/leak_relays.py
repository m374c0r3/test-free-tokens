#!/usr/bin/env python3
"""Волна утечек, шаг 3: извлекаем пары (хост релея, ключ) из одних и тех же файлов утечек
и проверяем их живьём (GET /v1/models с ключом, затем chat с nonce).

Выход: data/leak_relays.json
"""
import collections
import json
import os
import random
import re
import string
import subprocess
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "leak_scangit.json")
OUT = os.path.join(ROOT, "data", "leak_relays.json")
NONCE = "OK-rl" + "".join(random.choices(string.ascii_lowercase + string.digits, k=3))

URL_RE = re.compile(r"https?://[a-zA-Z0-9][a-zA-Z0-9.\-]*(?::\d+)?(?:/[A-Za-z0-9._\-/]*)?")
SECRET_RE = re.compile(
    r"(sk-ant-[A-Za-z0-9_\-]{20,}|sk-proj-[A-Za-z0-9_\-]{20,}|sk-or-v1-[A-Za-z0-9]{20,}"
    r"|sk-[A-Za-z0-9_\-]{20,}|hf_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_\-]{30,}"
    r"|nvapi-[A-Za-z0-9_\-]{20,}|gsk_[A-Za-z0-9]{20,}|xai-[A-Za-z0-9_]{20,}"
    r"|pplx-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|csk-[a-z0-9]{20,})")

# хосты, которые НЕ являются инференс-релеями
NOISE = re.compile(
    r"(notion\.site|facebook|fbcdn|twitter|twimg|instagram|youtube|gstatic|cloudflare|jsdelivr|"
    r"unpkg|bootstrap|imgbb|postimg|t\.me|wa\.me|slack\.com|amazonaws|s3\.|github|gitlab|linkedin|"
    r"medium\.com|substack|wordpress|wix|shopify|blogspot|squarespace|archive\.org|wikipedia|"
    r"stackoverflow|reddit|pinterest|vimeo|tiktok|spotify|apple\.com|microsoft\.com|npmjs|pypi|"
    r"w3\.org|schema\.org|fonts\.|gravatar|duckduckgo|bing\.com|yahoo|mail\.ru|qq\.com|baidu|"
    r"mapbox|themoviedb|telegram\.org|edamam|coingecko|openweathermap|sendinblue|segment\.io|"
    r"apify|vercel\.com|mollie|github\.com|letsencrypt|myqcloud|back4app|vectorcharts|tencentmusic|"
    r"getbring|sfacg|safaricom|simpledemo\.onap\.org|checklists\.keeoon\.dev|xfg\.im)")

# известные лидеры-агрегаторы (уже в README как каталоги, не «устройство»)
ALREADY = {"generativelanguage.googleapis.com", "api.openai.com", "api.anthropic.com",
           "api.groq.com", "api.cerebras.ai", "api.x.ai", "api.perplexity.ai",
           "integrate.api.nvidia.com", "router.huggingface.co", "openrouter.ai",
           "api.deepseek.com", "api.mistral.ai", "api.together.xyz"}


def host_of(u):
    return re.sub(r"^https?://", "", u).split("/")[0].split(":")[0].lower()


def curl(url, key=None, body=None, timeout=30):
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
    src = json.load(open(SRC, encoding="utf-8"))
    pairs = collections.defaultdict(set)   # host -> keys
    repos = collections.defaultdict(set)
    evidence = {}

    for r in src["rows"]:
        ctx = r.get("context") or ""
        secs = r.get("secrets_in_file") or []
        if not secs:
            continue
        urls = [u for u in URL_RE.findall(ctx)]
        hosts = {host_of(u) for u in urls if not NOISE.search(host_of(u))}
        hosts = {h for h in hosts if h not in ALREADY and not h.startswith("127.")
                 and h != "localhost" and not h.startswith("192.168.") and not h.startswith("10.")}
        for h in hosts:
            for s in secs:
                pairs[h].add(s)
            repos[h].add(r.get("repo", ""))
            evidence.setdefault(h, r.get("raw_url") or r.get("file_url", ""))

    print(f"хостов-кандидатов: {len(pairs)}", flush=True)
    results = []
    for h, keys in sorted(pairs.items(), key=lambda kv: -len(kv[1])):
        base = "https://" + h
        alive_key = None
        models = []
        for s in list(keys)[:6]:
            code, body = curl(base + "/v1/models", key=s)
            if code == "200":
                try:
                    models = [m["id"] for m in json.loads(body).get("data", [])][:20]
                except Exception:
                    models = []
                if models:
                    alive_key = s
                    break
        rec = {"host": h, "base": base + "/v1", "keys_found": len(keys),
               "working_key": alive_key, "models_count": len(models), "models_sample": models[:8],
               "chat_http": "", "nonce_ok": False, "snippet": "",
               "repos": sorted(x for x in repos[h] if x)[:5], "evidence": evidence.get(h, "")}
        if alive_key and models:
            body2 = {"model": models[0], "max_tokens": 20,
                     "messages": [{"role": "user", "content": f"Reply with exactly: {NONCE}"}]}
            c2, b2 = curl(base + "/v1/chat/completions", key=alive_key, body=body2)
            rec["chat_http"] = c2
            rec["nonce_ok"] = NONCE in b2
            rec["snippet"] = b2[:240].replace("\n", " ")
        results.append(rec)
        flag = "ALIVE" if rec["nonce_ok"] else ("models" if alive_key else "   -")
        print(f"{flag:6s} {h:34s} keys={len(keys):3d} models={len(models):3d} chat={rec['chat_http']:4s} "
              f"{rec['snippet'][:70]}", flush=True)

    out = {"date": "2026-12-31", "nonce": NONCE,
           "note": "пары (хост релея -> ключ) из утечек scangit/GitHub; проверено GET /v1/models и чат с nonce",
           "hosts": len(results),
           "with_working_key": sum(1 for r in results if r["working_key"]),
           "nonce_ok": sum(1 for r in results if r["nonce_ok"]),
           "devices": results}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print("\n", json.dumps({k: v for k, v in out.items() if k != "devices"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
