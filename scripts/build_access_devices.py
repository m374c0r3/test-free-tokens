#!/usr/bin/env python3
"""Единый реестр «устройств с доступом» из утечек.

Суммирует:
  data/leak_scangit.json      — сырые утечки (типы секретов × файлы × маскированные ключи)
  data/leak_inventory.json    — хосты из контекста утечек
  data/leak_relays.json       — пары (релей→ключ), проверенные живыми запросами
  data/leak_verified.json     — проверка ключей у публичных провайдеров по префиксу
  data/leak_verified_hosts.json — проверка ключей на релей-хостах

Классификация устройств:
  relay        — self-hosted релей new-api/one-api/прокси (api.holdai.top, api.agnes-ai.cn, ...)
  inference    — Ollama / vLLM / LM Studio / llama.cpp (порт 11434/1234/8000/…)
  provider     — публичный LLM-провайдер (Google, OpenAI, Anthropic, Groq, …)
  stream       — медиа-поток/прочее (HLS, .m3u8) — не инференс
  other        — не классифицировано

Выход: data/access_devices.json (канонический реестр) + data/access_devices.md сводка
"""
import collections
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")

PROVIDERS = {
    "generativelanguage.googleapis.com": "google", "api.openai.com": "openai",
    "api.anthropic.com": "anthropic", "api.groq.com": "groq", "api.cerebras.ai": "cerebras",
    "api.x.ai": "xai", "api.perplexity.ai": "perplexity", "integrate.api.nvidia.com": "nvidia",
    "router.huggingface.co": "huggingface", "openrouter.ai": "openrouter",
    "api.deepseek.com": "deepseek", "api.mistral.ai": "mistral", "api.together.xyz": "together",
    "api.moonshot.ai": "moonshot", "api.zhizengzeng.com": "zhizengzeng",
    "fumin.ai": "fumin", "ai.n1ghtw1nd.com": "n1ghtw1nd",
}

NOISE = re.compile(
    r"(notion\.site|facebook|fbcdn|twitter|twimg|instagram|youtube|gstatic|cloudflare|jsdelivr|unpkg|"
    r"bootstrap|imgbb|postimg|t\.me|wa\.me|slack\.com|amazonaws|s3\.|github|gitlab\.com|linkedin|"
    r"medium\.com|substack|wordpress|wix|shopify|blogspot|squarespace|archive\.org|wikipedia|"
    r"stackoverflow|reddit|pinterest|vimeo|tiktok|spotify|apple\.com|microsoft\.com|npmjs|pypi|"
    r"w3\.org|schema\.org|fonts\.|gravatar|duckduckgo|bing\.com|yahoo|mail\.ru|qq\.com|baidu|"
    r"mapbox|themoviedb|telegram\.org|edamam|coingecko|openweathermap|sendinblue|segment\.io|apify|"
    r"vercel\.com|mollie|letsencrypt|myqcloud|back4app|vectorcharts|tencentmusic|getbring|sfacg|"
    r"safaricom|simpledemo\.onap\.org|checklists\.keeoon\.dev|xfg\.im|canva\.com|wikimedia|imgur|"
    r"cloudfront\.net|brightcove|amagi\.tv|streamlock\.net|supabase\.co|akamai|pluto\.tv|v2ex|"
    r"buttondown|browserstack|terraform\.io|canva|java\.net|opencaster|ercdn\.net|amazon\.com|"
    r"jetstre\.am|mariantek|finmars|x\.com|dexscreener|imamhossaintv|now3|voxtvhd|ondadigital|"
    r"cross-media\.es|turknet|telemadrid|radiosmundiales|mcquack|fastcast4u|nowtv|tripsmarter|"
    r"hostlagarto|coninfo|wilohosting|streamlock|fastcast|htmlp|example\.|invalid|tustrea|anthropic|"
    r"gitee|sonarcloud|daios|canva|securityonline|medium|deepseek)")

KIND_RULES = [
    (re.compile(r"^(?:api\.)?(?:agnes-ai|holdai|gptsapi|dmxapi|zhizengzeng|nangeai|one-api|newapi|"
                r"relay|n1ghtw1nd|fumin|cipsup|v36\.cm|xfg\.im)"), "relay"),
    (re.compile(r"(ollama|vllm|litellm|lmstudio|llama|kobold|gradio|open-?webui|11434)"), "inference"),
    (re.compile(r"(ag-?nes|agnes)"), "relay"),
]


def kind_of(host, endpoints):
    if host in PROVIDERS:
        return "provider"
    eps = " ".join(endpoints)
    if ".m3u8" in eps:
        return "stream"
    if re.match(r"^\d+\.\d+\.\d+\.\d+$", host):
        return "ip_host"
    for rx, k in KIND_RULES:
        if rx.search(host):
            return k
    return "other"


def main():
    sc = json.load(open(os.path.join(D, "leak_scangit.json"), encoding="utf-8"))
    inv = json.load(open(os.path.join(D, "leak_inventory.json"), encoding="utf-8"))
    rel = json.load(open(os.path.join(D, "leak_relays.json"), encoding="utf-8"))
    ver = json.load(open(os.path.join(D, "leak_verified.json"), encoding="utf-8"))
    verh = json.load(open(os.path.join(D, "leak_verified_hosts.json"), encoding="utf-8"))

    # агрегаты по хостам
    devices = collections.OrderedDict()

    def dev(host):
        return devices.setdefault(host, {
            "host": host, "kind": "other", "endpoints": set(), "secrets": set(),
            "working_key": "",
            "repos": set(), "sources": set(), "verified": None, "chat_ok": False,
            "models": [], "evidence": "", "notes": []})

    # 1) из relay-проверки (самое ценное)
    for r in rel["devices"]:
        d = dev(r["host"])
        d["endpoints"].add(r["base"])
        d["repos"].update(r["repos"])
        d["sources"].add("scangit+leak_relays")
        d["evidence"] = r.get("evidence", "")
        d["models"] = r.get("models_sample", [])
        d["chat_ok"] = bool(r.get("nonce_ok"))
        d["verified"] = {"models_http": "200" if r.get("working_key") else "",
                         "chat_http": r.get("chat_http", ""), "nonce_ok": r.get("nonce_ok", False)}
        if r.get("working_key"):
            d["secrets"].add(r["working_key"])
            d["working_key"] = r["working_key"]
        if r.get("snippet"):
            d["notes"].append(r["snippet"][:120])

    # 2) из инвентаря (контекстные хосты)
    for r in inv["devices"]:
        d = dev(r["host"])
        d["endpoints"].update(r["endpoints"])
        d["secrets"].update(r["secrets"])
        d["repos"].update(r["repos"])
        d["sources"].add("scangit+leak_inventory")
        if not d["evidence"]:
            d["evidence"] = r.get("example_file", "")

    # 3) верификация по префиксам ключей (только для провайдеров)
    for r in ver.get("results", []):
        host = r["host"]
        d = dev(host)
        d["verified"] = d["verified"] or {"models_http": "", "chat_http": r["http"],
                                          "nonce_ok": r["nonce_ok"]}
        d["sources"].add("leak_verified")

    # 4) верификация на релей-хостах
    for r in verh.get("results", []):
        d = dev(r["host"])
        d["verified"] = d["verified"] or {"models_http": r["models_http"],
                                          "chat_http": r["chat_http"], "nonce_ok": r["nonce_ok"]}
        if r["nonce_ok"]:
            d["chat_ok"] = True
            d["secrets"].add(r["secret"])
            d["models"] = d["models"] or r.get("models_sample", [])
        d["sources"].add("leak_verified_hosts")

    out = []
    dropped = 0
    for host, d in devices.items():
        if NOISE.search(host):
            dropped += 1
            continue
        k = kind_of(host, d["endpoints"])
        out.append({
            "host": host, "kind": k, "provider": PROVIDERS.get(host),
            "endpoints": sorted(d["endpoints"])[:12],
            "access": "api_key" if d["secrets"] else "unknown",
            "secrets_count": len(d["secrets"]),
            "secrets_sample": sorted(d["secrets"])[:4],
            "working_key": d.get("working_key", ""),
            "repos": sorted(x for x in d["repos"] if x)[:8],
            "sources": sorted(d["sources"]),
            "verified": d["verified"], "chat_ok": d["chat_ok"],
            "models": d["models"][:10],
            "evidence": d["evidence"], "notes": d["notes"][:2],
        })

    out.sort(key=lambda x: (not x["chat_ok"], -x["secrets_count"]))
    by_kind = collections.Counter(x["kind"] for x in out)
    payload = {
        "date": "2026-12-31",
        "title": "Реестр устройств с доступом из утечек (scangit.org/leaked-keys → GitHub raw)",
        "schema": {
            "host": "домен/IP устройства", "kind": "relay|inference|provider|stream|ip_host|other",
            "endpoints": "URL, где найден ключ/контекст", "access": "api_key|unknown",
            "secrets_sample": "первые 4 полных значения", "verified": "результат живого запроса",
            "chat_ok": "nonce-подтверждение работы чата", "models": "список моделей с устройства",
            "evidence": "raw.githubusercontent URL исходного файла", "repos": "репозитории-источники",
        },
        "totals": {
            "devices_raw": len(devices), "devices": len(out), "noise_dropped": dropped,
            "by_kind": dict(by_kind),
            "with_secrets": sum(1 for x in out if x["secrets_count"]),
            "chat_ok": sum(1 for x in out if x["chat_ok"]),
            "with_models": sum(1 for x in out if x["models"]),
        },
        "inference_sources": {
            "row_types": sc["types"],
            "rows": sc["stats"]["rows"], "files_fetched": sc["stats"]["files_fetched"],
            "unique_secrets": sc["stats"]["unique_secrets"],
        },
        "devices": out,
    }
    with open(os.path.join(D, "access_devices.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=1, ensure_ascii=False)

    md = [f"# Устройства с доступом из утечек — {payload['date']}", "",
          f"📊 устройств: **{len(out)}** (шум отброшен: {dropped}); "
          f"с секретами: **{payload['totals']['with_secrets']}**; "
          f"чат подтверждён nonce: **{payload['totals']['chat_ok']}**", ""]
    md += ["## По типу", "", "| kind | количество |", "|---|---|"]
    for k, n in by_kind.most_common():
        md.append(f"| {k} | {n} |")
    md += ["", "## Релеи с подтверждённым доступом (chat nonce OK)", "",
           "| host | модели | ключ | основание |", "|---|---|---|---|"]
    for x in out:
        if x["chat_ok"]:
            md.append(f"| `{x['host']}` | {', '.join(x['models'][:4])} ({len(x['models'])}) | "
                      f"`{(x.get('working_key') or (x['secrets_sample'] or ['-'])[0])[:30]}…` | "
                      f"{x['kind']} · {x['evidence'][:70]} |")
    md += ["", "## Прочие релеи/инференс-хосты с ключами (без nonce)", "",
           "| host | kind | ключей | модели | заметка |", "|---|---|---|---|---|"]
    for x in out:
        if not x["chat_ok"] and x["secrets_count"] and x["kind"] in ("relay", "inference", "ip_host"):
            note = (x["notes"][0] if x["notes"] else "")[:60]
            md.append(f"| `{x['host']}` | {x['kind']} | {x['secrets_count']} | {len(x['models'])} | {note} |")
    with open(os.path.join(D, "access_devices.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    print(json.dumps(payload["totals"], ensure_ascii=False))
    print("md lines:", len(md))


if __name__ == "__main__":
    main()
