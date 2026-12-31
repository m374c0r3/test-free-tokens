#!/usr/bin/env python3
"""Поиск keyless-инференса в публичных демо Hugging Face Spaces (Gradio API).

Идея (подсказка Duck.ai): тысячи chat-демо на hf.space отдают Gradio-эндпоинт
без какой-либо авторизации. Схема:
    GET  https://<sub>.hf.space/gradio_api/info        -> named_endpoints
    POST https://<sub>.hf.space/gradio_api/call/<name> {"data":[...]}  -> event_id
    GET  https://<sub>.hf.space/gradio_api/call/<name>/<event_id>      -> SSE
"""
import json, re, sys, urllib.request, urllib.error, concurrent.futures

UA = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
TIMEOUT = 30


def get(url, timeout=TIMEOUT):
    r = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, repr(e)


def post(url, data, timeout=TIMEOUT):
    r = urllib.request.Request(url, data=json.dumps(data).encode(), headers=UA, method="POST")
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, repr(e)


def gradio_call(sub, api_name, args):
    st, body = post(f"{sub}/gradio_api/call/{api_name}", {"data": args})
    if st != 200:
        return st, body[:200]
    try:
        eid = json.loads(body)["event_id"]
    except Exception:
        return st, body[:200]
    st2, sse = get(f"{sub}/gradio_api/call/{api_name}/{eid}", timeout=120)
    texts = re.findall(r'"data":\s*(\[.*?\])', sse)
    return st2, (texts[-1][:300] if texts else sse[:300])


def main():
    st, body = get("https://huggingface.co/api/spaces?search=chat&sort=likes&direction=-1&limit=100")
    spaces = json.loads(body)
    subs = [f"https://{s['id'].replace('/', '-').lower()}.hf.space" for s in spaces]
    for sub, s in zip(subs, spaces):
        st, info = get(sub + "/gradio_api/info", timeout=15)
        if st != 200 or '"named_endpoints"' not in info:
            continue
        try:
            eps = json.loads(info)["named_endpoints"]
        except Exception:
            continue
        names = [n for n in eps if re.search(r"chat|generate|respond|answer|submit|predict|infer", n, re.I)]
        print(f"{s['id']}  {s.get('likes')}  eps={list(eps)}  pick={names}", flush=True)
        for n in names[:2]:
            params = eps[n].get("parameters", [])
            args = []
            for i, p in enumerate(params):
                t = (p.get("type") or {}).get("type")
                nm = (p.get("parameter_name") or "").lower()
                if p.get("parameter_has_default"):
                    args.append(p.get("parameter_default"))
                elif t == "string" and i == 0:
                    args.append("Reply with exactly: OK")
                elif t == "string":
                    args.append("You are a helpful assistant.")
                elif "token" in nm and t in ("number", "integer"):
                    args.append(40)
                elif t in ("number", "integer"):
                    args.append(p.get("example_input") or 0.6)
                elif t == "boolean":
                    args.append(False)
                else:
                    args.append(None)
            if not args:
                continue
            code, out = gradio_call(sub, n.lstrip("/"), args)
            print(f"    {n} {code} {out[:180]!r}", flush=True)


if __name__ == "__main__":
    main()
