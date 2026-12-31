#!/usr/bin/env python3
"""Keyless «веб-чаты» без ключа/аккаунта — не OpenAI-совместимые, но зовутся напрямую.

Все протоколы вытащены из исходников xtekky/gpt4free (g4f/Provider/free/*) или
найдены по коду сайта, затем проверены живым запросом с уникальным nonce.

Запуск:  python3 scripts/keyless_web_chats.py
"""
import hashlib, json, random, re, sys, urllib.parse, urllib.request, urllib.error

UA_CHROME = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
             "Chrome/148.0.0.0 Safari/537.36")


def _post(url, body, headers, timeout=60):
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, repr(e)


def _get(url, headers, timeout=30):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, repr(e)


# ---------------------------------------------------------------- ChatJimmy
def chatjimmy(prompt):
    """POST https://chatjimmy.ai/api/chat  (модель llama3.1-8B, Taalas)"""
    body = json.dumps({
        "messages": [{"role": "user", "content": prompt}],
        "chatOptions": {"selectedModel": "llama3.1-8B", "systemPrompt": "", "topK": 8},
        "attachment": None,
    }).encode()
    st, out = _post("https://chatjimmy.ai/api/chat", body, {
        "Content-Type": "application/json", "User-Agent": UA_CHROME,
        "Origin": "https://chatjimmy.ai", "Referer": "https://chatjimmy.ai/"})
    return st, re.sub(r"<\|stats\|>.*?<\|/stats\|>", "", out, flags=re.S).strip()[:200]


# ---------------------------------------------------------------- PhindAI
def phindai(prompt):
    """GET phindai.org -> X-WP-Nonce, POST /wp-json/phind/v1/chat  (free 30/сутки)"""
    st, html = _get("https://phindai.org/", {"User-Agent": UA_CHROME})
    m = re.search(r'"nonce":"([a-f0-9]+)"', html)
    if not m:
        return 0, "no nonce"
    body = json.dumps({"message": prompt}).encode()
    st, out = _post("https://phindai.org/wp-json/phind/v1/chat", body, {
        "Content-Type": "application/json", "User-Agent": UA_CHROME,
        "Origin": "https://phindai.org", "Referer": "https://phindai.org/",
        "X-WP-Nonce": m.group(1)})
    return st, out[:300]


# ---------------------------------------------------------------- Yqcloud (binjie)
def yqcloud(prompt):
    """POST https://api.binjie.fun/api/generateStream  (чат-фронт chat9.yqcloud.top)"""
    body = json.dumps({"prompt": prompt, "userId": "#/chat/1", "network": True,
                       "system": "", "withoutContext": True, "stream": False}).encode()
    st, out = _post("https://api.binjie.fun/api/generateStream", body, {
        "Content-Type": "application/json", "User-Agent": UA_CHROME,
        "Origin": "https://chat9.yqcloud.top", "Referer": "https://chat9.yqcloud.top/"})
    return st, out.strip()[:200]


# ---------------------------------------------------------------- DeepAI
def deepai(prompt):
    """POST api.deepai.org/hacking_is_a_serious_crime с минтингом tryit-ключа."""
    ua = UA_CHROME
    rnd = str(round(random.random() * 100000000000))
    md5 = lambda s: hashlib.md5(s.encode()).hexdigest()[::-1]
    h1 = md5(ua + rnd + "hackers_become_a_little_stinkier_every_time_they_hack")
    h2 = md5(ua + h1)
    h3 = md5(ua + h2)
    key = f"tryit-{rnd}-{h3}"
    import uuid
    form = {
        "chat_style": "chat",
        "chatHistory": json.dumps([{"role": "user", "content": prompt}]),
        "model": "standard",
        "session_uuid": str(uuid.uuid4()),
        "sensitivity_request_id": str(uuid.uuid4()),
        "hacker_is_stinky": "very_stinky",
        "enabled_tools": json.dumps(["image_generator", "image_editor"], separators=(",", ":")),
    }
    body = urllib.parse.urlencode(form).encode()
    st, out = _post("https://api.deepai.org/hacking_is_a_serious_crime", body, {
        "Content-Type": "application/x-www-form-urlencoded", "api-key": key,
        "User-Agent": ua, "Origin": "https://deepai.org", "Referer": "https://deepai.org/chat"})
    return st, out.strip()[:200]


# ---------------------------------------------------------------- Inflection Pi
def inflect_pi(prompt):
    """pi.ai: POST /api/chat/start -> sid + cookies (x-api-version: 3),
    затем POST /api/chat {"text","conversation","mode":"BASE"} -> SSE `data: {"text":...}`.
    Куки обязательны: без них второй запрос даёт 401 Unauthorized.
    """
    import http.cookiejar
    import urllib.request as ur
    cj = http.cookiejar.CookieJar()
    op = ur.build_opener(ur.HTTPCookieProcessor(cj))
    h = {"Content-Type": "application/json", "Accept": "application/json",
         "x-api-version": "3", "User-Agent": UA_CHROME,
         "Origin": "https://pi.ai", "Referer": "https://pi.ai/talk"}
    r = ur.Request("https://pi.ai/api/chat/start", data=b"{}", headers=h, method="POST")
    d = json.loads(op.open(r, timeout=30).read())
    sid = d["conversations"][0]["sid"]
    body = json.dumps({"text": prompt, "conversation": sid, "mode": "BASE"}).encode()
    r2 = ur.Request("https://pi.ai/api/chat", data=body, headers=h, method="POST")
    try:
        with op.open(r2, timeout=90) as resp:
            st, out = resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:200]
    txt = "".join(json.loads(m)["text"] for m in re.findall(r'data: (\{"text":.*?\})', out))
    return st, txt[:200]


PROVIDERS = [
    ("chatjimmy", chatjimmy, "https://chatjimmy.ai/api/chat"),
    ("phindai", phindai, "https://phindai.org/wp-json/phind/v1/chat"),
    ("yqcloud", yqcloud, "https://api.binjie.fun/api/generateStream"),
    ("deepai", deepai, "https://api.deepai.org/hacking_is_a_serious_crime"),
    ("inflect-pi", inflect_pi, "https://pi.ai/api/chat"),
]


if __name__ == "__main__":
    nonce = "OK-" + "".join(random.choice("abcdefghijkmnpqrstuvwxyz23456789") for _ in range(5))
    print("nonce:", nonce)
    for name, fn, url in PROVIDERS:
        st, out = fn(f"Reply with exactly: {nonce}")
        good = nonce in out
        print(f"{name:10s} {st} {'OK' if good else '  '} {out[:120]!r}")
