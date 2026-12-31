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


# ---------------------------------------------------------------- ToolBaz
def toolbaz(prompt, model="gpt-5"):
    """data.toolbaz.com: POST token.php (минтинг capcha-токена из base64-JSON)
    -> POST writing.php (form: text, capcha, model, session_id). 22 модели,
    в т.ч. gpt-5, claude-sonnet-4, gemini-2.5-pro, deepseek-r1, grok-4-fast, o3-mini.
    """
    import base64, random, string, time, uuid
    rnd = lambda n: "".join(random.choices(string.ascii_letters + string.digits, k=n))
    payload = {
        "bR6wF": {"nV5kP": UA_CHROME, "lQ9jX": "en-US", "sD2zR": "431x958", "tY4hL": "UTC",
                  "pL8mC": "Linux armv81", "cQ3vD": 2026, "hK7jN": time.gmtime().tm_hour},
        "uT4bX": {"mM9wZ": [], "kP8jY": []},
        "tuTcS": int(time.time()), "tDfxy": None, "RtyJt": str(uuid.uuid4()),
    }
    tok = "d8TW0v" + base64.b64encode(json.dumps(payload).encode()).decode()
    sid = rnd(36)
    body = urllib.parse.urlencode({"session_id": sid, "token": tok}).encode()
    st, out = _post("https://data.toolbaz.com/token.php", body, {
        "Content-Type": "application/x-www-form-urlencoded", "User-Agent": UA_CHROME,
        "Referer": "https://toolbaz.com/"})
    try:
        cap = json.loads(out)["token"]
    except Exception:
        return st, out[:200]
    body2 = urllib.parse.urlencode({"text": prompt, "capcha": cap, "model": model,
                                    "session_id": sid}).encode()
    st2, out2 = _post("https://data.toolbaz.com/writing.php", body2, {
        "Content-Type": "application/x-www-form-urlencoded", "User-Agent": UA_CHROME,
        "Referer": "https://toolbaz.com/"})
    return st2, re.sub(r"\[model:.*?\]", "", out2).strip()[:200]


# ---------------------------------------------------------------- IFM K2 Horizon (MBZUAI)
def ifm_k2(prompt, model="IFM/K2-Horizon-375B-A23B"):
    """chat.ifm.ai/api/guest/chat/completions — гостевая арена K2 Horizon 375B-A23B.
    Ответ reasoning-модели: текст в choices[0].message.content (может быть null),
    размышления — в .reasoning; нужен запас max_tokens (иначе finish_reason=length).
    """
    import uuid
    body = json.dumps({"stream": False, "model": model, "chat_id": str(uuid.uuid4()),
                       "messages": [{"role": "user", "content": prompt}], "params": {},
                       "features": {"web_search": False}, "max_tokens": 400}).encode()
    st, out = _post("https://chat.ifm.ai/api/guest/chat/completions", body, {
        "Content-Type": "application/json", "Accept": "application/json",
        "User-Agent": UA_CHROME, "Origin": "https://chat.ifm.ai",
        "Referer": "https://chat.ifm.ai/guest"})
    try:
        d = json.loads(out)
        msg = d["choices"][0]["message"]
        txt = (msg.get("content") or "") + " | reasoning=" + str(msg.get("reasoning") or "")[:60]
        return st, txt.strip()[:200]
    except Exception:
        return st, out[:200]


# ---------------------------------------------------------------- Miklium (Vercel)
def miklium(prompt):
    """miklium.vercel.app/api/chatbot — {message, response_stacking, personality}."""
    body = json.dumps({"message": prompt, "response_stacking": 4,
                       "personality": "default"}).encode()
    st, out = _post("https://miklium.vercel.app/api/chatbot", body, {
        "Content-Type": "application/json", "User-Agent": UA_CHROME,
        "Origin": "https://miklium.vercel.app", "Referer": "https://miklium.vercel.app/"})
    try:
        d = json.loads(out)
        return st, str(d.get("response") or out)[:200]
    except Exception:
        return st, out[:200]


# ---------------------------------------------------------------- NoteGPT
def notegpt(prompt, model="gpt-4.1-mini"):
    """notegpt.io: GET /api/v1/ai-tab/get-prod-config -> {t,nonce,sign,secret_key,app_id,uid},
    затем POST /api/v2/llm/completions?<config> c тем же JSON. Живые модели:
    только gpt-4.1-mini и gpt-4o-mini (остальные -> code 164001 wrong/missing params).
    """
    _, raw = _get("https://notegpt.io/api/v1/ai-tab/get-prod-config",
                  {"Accept": "*/*", "User-Agent": UA_CHROME,
                   "Origin": "https://notegpt.io",
                   "Referer": "https://notegpt.io/ai-chat"})
    try:
        cfg = json.loads(raw)["data"]
    except Exception:
        return 0, raw[:200]
    url = "https://notegpt.io/api/v2/llm/completions?" + urllib.parse.urlencode(cfg)
    body = json.dumps({"text": f"[user]{prompt}[/user]", "end_flag": True,
                       "streaming": True, "model": model}).encode()
    st, out = _post(url, body, {"Content-Type": "application/json",
                                "Accept": "*/*", "User-Agent": UA_CHROME,
                                "Origin": "https://notegpt.io",
                                "Referer": "https://notegpt.io/ai-chat"})
    txt = "".join(json.loads(m)["message"]
                  for m in re.findall(r'data: (\{"message".*?\})', out))
    return st, (txt or out[:200])


# ---------------------------------------------------------------- Netwrck
def netwrck(prompt, model="inclusionai/ling-3.0-flash"):
    """netwrck.com/api/chatpred_or (плоский текст в кавычках) и /api/chatpred
    ({"success":true,"data":...}). 3 бесплатные модели, лимит 20 сообщений на IP
    (далее 429 free_limit_reached).
    """
    body = json.dumps({"query": prompt, "context": "You are a helpful assistant.",
                       "examples": [], "greeting": "Hello! I'm a helpful assistant. How can I help you today?",
                       "model_name": model, "username": "User", "character": "",
                       "web_tools": False}).encode()
    st, out = _post("https://netwrck.com/api/chatpred_or", body, {
        "Content-Type": "application/json", "Accept": "application/json",
        "User-Agent": UA_CHROME, "Origin": "https://netwrck.com",
        "Referer": "https://netwrck.com/"})
    try:
        return st, str(json.loads(out))[:200]
    except Exception:
        return st, out[:200]


# ---------------------------------------------------------------- GPT.me
def gptme(prompt, model="gpt-6-luna"):
    """gpt.me: POST /api/chat (SSE, OpenAI-совместимый), system-текст в поле `role`
    (в messages system-сообщений быть не должно). 5 сообщений/сутки на IP,
    GET /api/chat?credits=1 — остаток. Фактически роутит на deepseek-flash-latest.
    """
    body = json.dumps({"model": model, "role": "",
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    st, out = _post("https://gpt.me/api/chat", body, {
        "Content-Type": "application/json", "Accept": "text/event-stream",
        "User-Agent": UA_CHROME, "Referer": "https://gpt.me/chat",
        "Origin": "https://gpt.me"})
    txt = "".join(json.loads(m).get("choices", [{}])[0].get("delta", {}).get("content") or ""
                  for m in re.findall(r'data: (\{"id".*?\})\s*$', out, re.M))
    return st, (txt or out[:200])


PROVIDERS = [
    ("chatjimmy", chatjimmy, "https://chatjimmy.ai/api/chat"),
    ("phindai", phindai, "https://phindai.org/wp-json/phind/v1/chat"),
    ("yqcloud", yqcloud, "https://api.binjie.fun/api/generateStream"),
    ("deepai", deepai, "https://api.deepai.org/hacking_is_a_serious_crime"),
    ("inflect-pi", inflect_pi, "https://pi.ai/api/chat"),
    ("toolbaz", toolbaz, "https://data.toolbaz.com/writing.php"),
    ("ifm-k2", ifm_k2, "https://chat.ifm.ai/api/guest/chat/completions"),
    ("miklium", miklium, "https://miklium.vercel.app/api/chatbot"),
    ("notegpt", notegpt, "https://notegpt.io/api/v2/llm/completions"),
    ("netwrck", netwrck, "https://netwrck.com/api/chatpred_or"),
    ("gptme", gptme, "https://gpt.me/api/chat"),
]


if __name__ == "__main__":
    nonce = "OK-" + "".join(random.choice("abcdefghijkmnpqrstuvwxyz23456789") for _ in range(5))
    print("nonce:", nonce)
    for name, fn, url in PROVIDERS:
        st, out = fn(f"Reply with exactly: {nonce}")
        good = nonce in out
        print(f"{name:10s} {st} {'OK' if good else '  '} {out[:120]!r}")
