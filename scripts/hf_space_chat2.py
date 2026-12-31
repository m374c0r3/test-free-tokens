#!/usr/bin/env python3
"""Волна 2 по hf.space: берём список спейсов из нескольких поисковых запросов,
у каждого берём /gradio_api/info, зовём чат-эндпоинт и смотрим, что вернулось.
Печатаем только те, что реально ответили текстом (содержит OK/буквы).
"""
import json, re, urllib.request, urllib.error, urllib.parse, concurrent.futures

UA = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}


def get(url, timeout=20):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, repr(e)


def post(url, data, timeout=30):
    try:
        req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=UA, method="POST")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, repr(e)


def sse_text(sse):
    vals = re.findall(r'event: (\w+)\ndata: (.*)', sse)
    out = []
    for ev, data in vals:
        if ev == "complete":
            out.append(data)
    return " | ".join(out)[-400:] if out else sse[-400:]


def build_args(params):
    args = []
    for i, p in enumerate(params):
        t = (p.get("type") or {}).get("type")
        nm = (p.get("parameter_name") or "").lower()
        if p.get("parameter_has_default"):
            args.append(p.get("parameter_default"))
        elif t == "string" and i == 0:
            args.append("Reply with exactly: OK")
        elif t == "string":
            args.append("You are a helpful assistant. Be brief.")
        elif "token" in nm and t in ("number", "integer"):
            args.append(40)
        elif t in ("number", "integer"):
            args.append(p.get("example_input") or 0.7)
        elif t == "boolean":
            args.append(False)
        else:
            args.append(None)
    return args


def probe(space_id):
    sub = f"https://{space_id.replace('/', '-').lower()}.hf.space"
    st, info = get(sub + "/gradio_api/info", 15)
    if st != 200 or '"named_endpoints"' not in info:
        return None
    try:
        eps = json.loads(info)["named_endpoints"]
    except Exception:
        return None
    picks = [n for n in eps if re.search(r"chat|generate|respond|answer|predict|infer|reply", n, re.I)]
    for n in picks[:2]:
        params = eps[n].get("parameters", [])
        args = build_args(params)
        if not args:
            continue
        st2, body = post(f"{sub}/gradio_api/call/{n.lstrip('/')}", {"data": args})
        if st2 != 200:
            continue
        try:
            eid = json.loads(body)["event_id"]
        except Exception:
            continue
        st3, sse = get(f"{sub}/gradio_api/call/{n.lstrip('/')}/{eid}", 120)
        txt = sse_text(sse)
        if "error" in txt.lower() and "quota" in txt.lower():
            return f"{space_id} {sub}{n} :: ZEROGPU_QUOTA {txt[:120]}"
        if "error" not in txt.lower()[:60]:
            return f"{space_id} {sub}{n} :: {txt[:220]!r}"
    return f"{space_id} :: models-only/err"


def collect():
    ids = {}
    for q in ("qwen chat", "llm chat", "assistant chat", "chatbot demo", "deepseek chat",
              "llama chat", "mistral chat", "gemma chat", "chat openai"):
        st, body = get("https://huggingface.co/api/spaces?search=%s&sort=likes&direction=-1&limit=25"
                       % urllib.parse.quote(q), 30)
        if st != 200:
            continue
        try:
            for s in json.loads(body):
                ids[s["id"]] = s.get("likes", 0)
        except Exception:
            pass
    return ids


if __name__ == "__main__":
    ids = collect()
    print("spaces:", len(ids))
    with concurrent.futures.ThreadPoolExecutor(24) as ex:
        for r in ex.map(probe, list(ids)):
            if r:
                print(r, flush=True)
