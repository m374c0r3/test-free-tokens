import json, urllib.request, concurrent.futures, sys

UA = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

def chat(url, model, auth=None, timeout=70, tools=False):
    body = {"model": model, "messages": [{"role": "user", "content": "Reply with exactly: OK"}], "max_tokens": 40}
    if tools:
        body["tools"] = [{"type": "function", "function": {"name": "get_time", "description": "return current time", "parameters": {"type": "object", "properties": {}}}}]
        body["messages"][0]["content"] = "What time is it? Use the tool."
    h = dict(UA)
    if auth:
        h["Authorization"] = "Bearer " + auth
    r = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            d = json.loads(resp.read().decode("utf-8", "replace"))
        m = d["choices"][0]["message"]
        if tools:
            return f"200 tool_calls={bool(m.get('tool_calls'))} {str(m.get('tool_calls') or m.get('content'))[:80]!r}"
        return f"200 {str(m.get('content'))[:90]!r}"
    except urllib.error.HTTPError as e:
        return f"{e.code} {e.read().decode('utf-8','replace')[:170]!r}"
    except Exception as e:
        return f"ERR {str(e)[:120]!r}"

def run(items, tools=False):
    def w(it):
        label, url, model, auth = it
        return f"{label:<34} {chat(url, model, auth, tools=tools)}"
    with concurrent.futures.ThreadPoolExecutor(10) as ex:
        for r in ex.map(w, items):
            print(r, flush=True)

if __name__ == "__main__":
    items = [tuple(x) if len(x) > 3 else (x[0], x[1], x[2], None) for x in json.load(open(sys.argv[1]))]
    run(items, tools=(len(sys.argv) > 2))
