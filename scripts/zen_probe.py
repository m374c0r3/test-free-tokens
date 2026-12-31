import json, time, urllib.request, hashlib, os

BASE = "https://opencode.ai/zen/v1/chat/completions"
ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

def b62(n, width):
    out = ["0"] * width
    for i in range(width - 1, -1, -1):
        out[i] = ALPHABET[n % 62]
        n //= 62
    return "".join(out)

def inverted_ts(now_ms):
    cur = (now_ms << 12) + 1
    inv = (~cur) & 0xFFFFFFFFFFFF
    return format(inv, "012x")

def canonical_session(seed):
    digest = hashlib.sha256(("ses\x00" + seed).encode()).digest()
    tail = b62(int.from_bytes(digest[6:16], "big"), 14)
    return "ses_" + inverted_ts(int(time.time() * 1000)) + tail

TOOLS = [
 {"type":"function","function":{"name":"bash","description":"Run a shell command in the project workspace.","parameters":{"type":"object","properties":{"command":{"type":"string","description":"The command to run."},"description":{"type":"string","description":"What the command does."}},"required":["command"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"read","description":"Read a file from the filesystem.","parameters":{"type":"object","properties":{"filePath":{"type":"string","description":"Absolute path of the file to read."},"offset":{"type":"integer","description":"Line number to start reading from."},"limit":{"type":"integer","description":"Maximum number of lines to read."}},"required":["filePath"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"edit","description":"Edit a file by replacing an exact string.","parameters":{"type":"object","properties":{"filePath":{"type":"string","description":"Absolute path of the file."},"oldString":{"type":"string","description":"Exact text to replace."},"newString":{"type":"string","description":"Replacement text."}},"required":["filePath","oldString","newString"],"additionalProperties":False}}},
]

def call(model, prompt="Reply with exactly: OK", session=None, max_tokens=40):
    sid = session or canonical_session(prompt + str(time.time()))
    body = {"model": model, "messages":[{"role":"user","content":prompt}],
            "tools": TOOLS, "tool_choice": "none", "stream": True, "max_tokens": max_tokens}
    h = {
     "Content-Type":"application/json",
     "Authorization":"Bearer public",
     "user-agent": f"opencode/1.18.31 (linux x64; node22.0.0)",
     "x-opencode-client":"cli",
     "x-opencode-session": sid,
     "x-opencode-session-id": sid,
     "x-session-affinity": sid,
     "X-Session-Id": sid,
     "x-opencode-project":"global",
    }
    r = urllib.request.Request(BASE, data=json.dumps(body).encode(), headers=h)
    out = []
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            code = resp.status
            for line in resp:
                line = line.decode("utf-8","replace").strip()
                if line.startswith("data:"):
                    d = line[5:].strip()
                    if d == "[DONE]": break
                    try:
                        j = json.loads(d)
                        ch = (j.get("choices") or [{}])[0].get("delta",{}).get("content")
                        if ch: out.append(ch)
                    except Exception: pass
        return f"{code} {' '.join(''.join(out).split())[:160]!r}"
    except urllib.error.HTTPError as e:
        return f"{e.code} {e.read().decode('utf-8','replace')[:220]}"

if __name__ == "__main__":
    import sys
    for m in sys.argv[1:]:
        print(f"{m:<26} {call(m)}", flush=True)
        time.sleep(2)
