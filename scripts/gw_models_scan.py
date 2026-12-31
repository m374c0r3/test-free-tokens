#!/usr/bin/env python3
"""Скан каталогов /v1/models для списка шлюзов-кандидатов (волна 21).

Источник списка — internal/providers/providers.go из yanstd888/9routerx (381 провайдер),
отфильтровано по хостам, которых ещё нет в README.

Выход: data/gateway_catalogs.json  [{name, base, models_http, models_count, sample,
                                    chat_http, chat_ok, chat_snippet}]

Запуск: python3 scripts/gw_models_scan.py
"""
import concurrent.futures as cf
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "gateway_catalogs.json")
NONCE = "OK-gw7"

GATEWAYS = """
gisoo.pro|https://gisoo.pro/api/v1
api.ofox.ai|https://api.ofox.ai/v1
api.subq.ai|https://api.subq.ai/v1
api.mnnai.ru|https://api.mnnai.ru/v1
api.venice.ai|https://api.venice.ai/api/v1
api.cline.bot|https://api.cline.bot/api/v1
api.freemodel.dev|https://api.freemodel.dev/v1
atmorouter.dev|https://atmorouter.dev/v1
api.eurouter.ai|https://api.eurouter.ai/v1
api.nodecode.ai|https://api.nodecode.ai/v1
api.martllm.com|https://api.martllm.com/v1
api.meldport.com|https://api.meldport.com/v1
helixmind.online|https://helixmind.online/v1
hyper.charm.land|https://hyper.charm.land/v1
api.synthetic.new|https://api.synthetic.new/openai/v1
api.fastrouter.ai|https://api.fastrouter.ai/api/v1
api.inference.net|https://api.inference.net/v1
api.uncensored.com|https://api.uncensored.com/api/v1
api.ainative.studio|https://api.ainative.studio/api/v1
api.getwaterfall.org|https://api.getwaterfall.org/v1
api.getmegabrain.com|https://api.getmegabrain.com/api/openrouter/v1
agent-router.gaib.ai|https://agent-router.gaib.ai/v1
composite.lucidity.sh|https://composite.lucidity.sh/v1
api.apmix.ai|https://api.apmix.ai/v1
api.auriko.ai|https://api.auriko.ai/v1
api.atlara.ai|https://api.atlara.ai/v1
api.dit.ai|https://api.dit.ai/v1
api.dgrid.ai|https://api.dgrid.ai/v1
api.river.ai|https://api.river.ai/v1
ai.nube.sh|https://ai.nube.sh/api/v1
totu-ai.com|https://totu-ai.com/v1
api.literouter.com|https://api.literouter.com/v1
api.bluesminds.com|https://api.bluesminds.com/v1
api.demonroute.com|https://api.demonroute.com/v1
api.tokenreply.com|https://api.tokenreply.com/v1
api.powertokens.ai|https://api.powertokens.ai/v1
api.unifically.com|https://api.unifically.com/v1
api.openadapter.in|https://api.openadapter.in/v1
api.tokensmarket.ai|https://api.tokensmarket.ai/v1
www.zerolimitai.com|https://www.zerolimitai.com/api/v1
api.cloudcode.one|https://api.cloudcode.one/v1
api.openvecta.com|https://api.openvecta.com/v1
api.grokified.com|https://api.grokified.com/v1
api.freetheai.org|https://api.freetheai.org/v1
api.greenpt.ai|https://api.greenpt.ai/v1
api.lyceum.technology|https://api.lyceum.technology/openai/v1
api.xiaomimimo.com|https://api.xiaomimimo.com/v1
api.longcat.chat|https://api.longcat.chat/openai/v1
api.ant-ling.com|https://api.ant-ling.com/v1
chat.maritaca.ai|https://chat.maritaca.ai/api
inference.hetzner.com|https://inference.hetzner.com/api/v1
llm.kimchi.dev|https://llm.kimchi.dev/openai/v1
paraloncloud.com|https://paraloncloud.com/v1
api.chatanywhere.org|https://api.chatanywhere.org/v1
api.agnes-ai.cn|https://api.agnes-ai.cn/v1
api.y-api.bestvirtualgoods.com|https://api.y-api.bestvirtualgoods.com/v1
hermes.ai.unturf.com|https://hermes.ai.unturf.com/v1
us.inference.heroku.com|https://us.inference.heroku.com/v1
api.atria-asi.ai|https://api.atria-asi.ai/v1
api.zyloai.net|https://api.zyloai.net/v1
api.helbi.id|https://api.helbi.id/v1
api.haiper.ai|https://api.haiper.ai/v1
chenzk.top|https://chenzk.top/v1
microquickjs.com|https://microquickjs.com/v1
onomeo.com|https://onomeo.com/v1
api.1min.ai|https://api.1min.ai/api
api.syntx.ai|https://api.syntx.ai/v1
api.factory.ai|https://api.factory.ai/v1
apis.iflow.cn|https://apis.iflow.cn/v1
api.cerebrium.ai|https://api.cerebrium.ai/v4
api.x5lab.dev|https://api.x5lab.dev/v1
www.workbuddy.ai|https://www.workbuddy.ai/v2
yolo-auto.com|https://yolo-auto.com/v1
helyxai.space|https://helyxai.space/v1
tabitoken.com|https://tabitoken.com/v1
crof.ai|https://crof.ai/v1
ai.milq.ai|https://ai.milq.ai
api.freepi.ai|https://api.freepi.ai/v1
api.dl.new|https://api.dl.new/v1
api.axforge.ai|https://api.axforge.ai/v1
apihub.agnes-ai.com|https://apihub.agnes-ai.com/v1
www.scoutcode.dev|https://www.scoutcode.dev/v1
api.abliteratedllm.dev|https://api.abliteratedllm.dev/v1
api.plugsky.com|https://api.plugsky.com/v1
api.hanzo.ai|https://api.hanzo.ai/v1
api.orcarouter.ai|https://api.orcarouter.ai/v1
api.poixe.com|https://api.poixe.com/v1
api.runcrate.ai|https://api.runcrate.ai/v1
llm.chutes.ai|https://llm.chutes.ai/v1
api.aionlabs.ai|https://api.aionlabs.ai/v1
api.clod.io|https://api.clod.io/v1
api.kado.so|https://api.kado.so/v1
api.simplellm.eu|https://api.simplellm.eu/v1
chat.merkium.nl|https://chat.merkium.nl/v1
router.inference.ai.exchange|https://router.inference.ai.exchange/v1
api.gmi-serving.com|https://api.gmi-serving.com/v1
std.ai.id|https://std.ai.id/v1
openlapwing.org|https://openlapwing.org/v1
glhf.chat|https://glhf.chat/v1
api.nutrient.io|https://api.nutrient.io/ai/v1
"""


def curl(url, timeout=20):
    r = subprocess.run(["curl", "-sS", "-m", str(timeout), "-o", "-", "-w", "\n%{http_code}", url],
                       capture_output=True, text=True)
    try:
        body, code = r.stdout.rsplit("\n", 1)
    except Exception:
        return "", "000"
    return body, code.strip()


def probe(item):
    name, base = item
    body, code = curl(base.rstrip("/") + "/models")
    rec = {"name": name, "base": base, "models_http": code, "models_count": 0,
           "sample": [], "chat_http": "", "chat_ok": False, "chat_snippet": ""}
    ids = []
    if code == "200":
        try:
            ids = [m["id"] for m in json.loads(body).get("data", [])]
        except Exception:
            ids = []
        rec["models_count"] = len(ids)
        rec["sample"] = ids[:5]
    if ids:
        mdl = ids[0]
        payload = json.dumps({"model": mdl, "max_tokens": 20,
                              "messages": [{"role": "user",
                                            "content": f"Reply with exactly: {NONCE}"}]})
        r = subprocess.run(["curl", "-sS", "-m", "45", "-o", "-", "-w", "\n%{http_code}", "-X", "POST",
                            base.rstrip("/") + "/chat/completions", "-H", "Content-Type: application/json",
                            "-d", payload], capture_output=True, text=True)
        try:
            cb, cc = r.stdout.rsplit("\n", 1)
        except Exception:
            cb, cc = r.stdout, "000"
        rec["chat_http"] = cc.strip()
        rec["chat_ok"] = NONCE in cb
        rec["chat_snippet"] = cb[:160].replace("\n", " ")
    return rec


if __name__ == "__main__":
    tasks = [l.split("|") for l in GATEWAYS.strip().splitlines() if l.strip()]
    out = []
    with cf.ThreadPoolExecutor(20) as ex:
        for rec in ex.map(probe, tasks):
            out.append(rec)
            print(f"{rec['name']:30s} models={rec['models_http']:4s} n={rec['models_count']:5d} "
                  f"chat={rec['chat_http']:4s} ok={rec['chat_ok']}", flush=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"date": "2026-12-31", "source": "yanstd888/9routerx internal/providers/providers.go",
                   "nonce": NONCE, "gateways": out}, f, indent=1, ensure_ascii=False)
    ok = [r for r in out if r["chat_ok"]]
    print(f"\nитого {len(out)} шлюзов; /models=200 у {sum(1 for r in out if r['models_http']=='200')}; "
          f"чат 200+nonce у {len(ok)}: {[r['name'] for r in ok]}")
