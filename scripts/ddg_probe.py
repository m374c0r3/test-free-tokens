import json,urllib.request,urllib.error,base64,time
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
def post(url,body,hdrs):
    r=urllib.request.Request(url,data=json.dumps(body).encode(),headers=hdrs,method="POST")
    try:
        with urllib.request.urlopen(r,timeout=40) as resp: return resp.status, resp.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e: return e.code, e.read().decode('utf-8','replace')

def solve_challenge(vh, models):
    """x-vqd-hash-1 из /status — это base64(async function(){...}()), исполняемый в браузере.
    Без исполнения DDG отвечает 418 ERR_CHALLENGE. Здесь только фиксируем факт."""
    return None

def probe(model="gpt-6-luna", text="Reply with exactly: OK"):
    st=urllib.request.Request("https://duckduckgo.com/duckchat/v1/status",headers={"x-vqd-accept":"1","User-Agent":UA})
    try:
        with urllib.request.urlopen(st,timeout=30) as r:
            h=dict(r.headers); r.read()
    except urllib.error.HTTPError as e:
        return {"stage":"status","code":e.code}
    vh=h.get("x-vqd-hash-1") or h.get("X-Vqd-Hash-1")
    if not vh: return {"stage":"status","code":0,"note":"no x-vqd-hash-1 header"}
    try:
        js=base64.b64decode(vh).decode('utf-8','replace')
    except Exception as e:
        js=str(e)
    body={"model":model,"messages":[{"role":"user","content":[{"type":"text","text":text}]}],
          "canUseTools":False,"reasoningEffort":"none"}
    code,resp=post("https://duckduckgo.com/duckchat/v1/chat",body,{
        "Content-Type":"application/json","Accept":"text/event-stream","x-vqd-accept":"1",
        "User-Agent":UA,"X-Vqd-Hash-1":vh,"Origin":"https://duck.ai","Referer":"https://duck.ai/"})
    return {"stage":"chat","code":code,"resp":resp[:300],"challenge_js_len":len(js)}
if __name__=="__main__":
    print(json.dumps(probe(),ensure_ascii=False))
