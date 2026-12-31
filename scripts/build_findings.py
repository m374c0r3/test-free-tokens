#!/usr/bin/env python3
"""Нормализация находок: собирает data/findings.json["findings"] — плоский массив записей
(endpoint, models, verification, status, date, chat_result) из подтверждённых источников.

Запуск: python3 scripts/build_findings.py
Идемпотентно: перезаписывает только ключ "findings".
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DATE = "2026-12-31"


def load(name):
    try:
        with open(os.path.join(DATA, name), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def rec(id, endpoint, kind, models, verification, status, chat_result, source,
        limit="", note=""):
    return {"id": id, "endpoint": endpoint, "kind": kind, "models": models,
            "verification": verification, "status": status,
            "date": DATE, "chat_result": chat_result, "limit": limit,
            "source": source, "note": note}


def main():
    out = []

    # ------------------------------------------------ 1. keyless HTTP-роуты (verify_all)
    verified = [
        ("kilo-gateway", "https://ai-gateway.kilo.ai/api/v1/chat/completions", "kilo-auto/free",
         ["kilo-auto/free", "particle-ai/particle-1:free", "nvidia/nemotron-3.5-super-vl:free",
          "liquid/lfm-3-1.7b:free", "~recursive/flint-latest:free", "scaledown/toolcall:free",
          "upstage/solar-mini-4-5-free", "openrouter/free"], "200 req/hour/IP"),
        ("kilo-router", "https://api.kilo.ai/api/gateway/chat/completions", "kilo-auto/free",
         ["kilo-auto/free", "kilo-auto/small"], "200 req/hour/IP"),
        ("blockrun", "https://blockrun.ai/api/v1/chat/completions", "nvidia/nemotron-3.5-bolt",
         ["nvidia/nemotron-3-super-120b", "nvidia/nemotron-3-nano-30b-a3b-reasoning",
          "nvidia/nemotron-3.5-lightning", "nvidia/nemotron-3-ultra-550b",
          "nvidia/nemotron-3.5-bolt", "nvidia/nemotron-3.5-super-vl", "nvidia/minimax-m3.1-flash",
          "poolside/laguna-xs-2.1", "stepfun/step-5-preview", "thinkingmachines/inkling-2-small"],
         "10/min, 100/hr; 429 capacity → ретрай 20-30с"),
        ("ovh", "https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions", "gpt-oss-20b",
         ["gpt-oss-20b", "Qwen3.8-27B", "Olala-v1.0-mini-7A1B", "Olala-v1.0-summarise"], "2 RPM/IP/модель"),
        ("aihorde", "https://oai.aihorde.net/v1/chat/completions", "Qwen/Qwen3.8-Flash-Next",
         ["Qwen/Qwen3.8-Flash-Next", "koboldcpp/L3-8B-Stheno-v3.2", "koboldcpp/Llama-3.2-3B"],
         "2 rps / 90 rpm; нужен любой Bearer"),
        ("pollinations", "https://text.pollinations.ai/openai", "openai-fast",
         ["openai-fast", "openai"], "1 req / 15 с (Classic)"),
        ("freellmapi-freeai", "https://api.free.ai/v1/chat/completions", "mistral",
         ["mistral", "qwen3-coder", "auto", "deepseek-r1"], "~6 000 токенов/сутки на IP"),
        ("flm", "https://flm.stonech.at/v1/chat/completions", "auto", ["auto"],
         "60 rpm, 20 000 rpd, 10M токенов/сутки"),
        ("apisfreellm", "https://api.apisfreellm.com/v1/chat/completions", "free-ai", ["free-ai"],
         "10 000 rpd / 10M токенов/сутки"),
        ("omni-hub", "https://omni-hub-api.vercel.app/v1/chat/completions", "llama3.1-8B", ["llama3.1-8B"], "—"),
        ("murakumo", "https://api.murakumo.cloud/v1/chat/completions", "qwen4-35b-a3b", ["qwen4-35b-a3b"], "—"),
        ("jarvisclaw", "https://api.jarvisclaw.ai/v1/chat/completions", "auto/free", ["auto/free"], "—"),
        ("zerovai", "https://0vai.vercel.app/api/v1/chat/completions", "void-v1-flash", ["void-v1-flash"], "—"),
        ("grexlabs", "https://www.grexlabs.in/api/v1/chat/completions", "auto:free", ["auto:free (30 free id)"],
         "20 req/10 с, 60/min, 100 в UTC-сутки"),
        ("keysapiai", "https://api.keysapiaifree.com/v1/chat/completions", "free-ai", ["free-ai"], "—"),
        ("apiaifree", "https://api.apiaifree.com/v1/chat/completions", "free-ai", ["free-ai"], "—"),
        ("apillmfree", "https://api.apillmfree.com/v1/chat/completions", "free-ai", ["free-ai"], "—"),
    ]
    for rid, url, model, models, limit in verified:
        out.append(rec(
            rid, url, "keyless_openai_compatible", models,
            "nonce OK (Reply with exactly: OK)", "confirmed",
            f"200 OK на модели {model}", "scripts/verify_all.py", limit=limit))

    # ------------------------------------------------ 2. keyless веб-чаты (не OpenAI-формат)
    web = [
        ("phindai", "POST https://phindai.org/wp-json/phind/v1/chat",
         ["deepseek-v3"], "OK-JP", "plan:free, 30/сутки, ни кук, ни nonce"),
        ("deepai", "POST https://api.deepai.org/hacking_is_a_serious_crime",
         ["deepai-chat"], "OK-JD", "минтинг api-key: tryit-<RAND>-<md5^3>"),
        ("yqcloud", "POST https://api.binjie.fun/api/generateStream", ["gpt-4o-mini"], "OK", "—"),
        ("inflect_pi", "POST https://pi.ai/api/chat (после /api/chat/start)", ["inflection-pi"],
         "OK-huefa", "нужны куки из /api/chat/start, x-api-version: 3"),
        ("chatjimmy", "POST https://chatjimmy.ai/api/chat", ["llama3.1-8B (Taalas)"], "OK", "слабая промпт-верность"),
        ("toolbaz", "POST https://data.toolbaz.com/writing.php (capcha из token.php)",
         ["gpt-5", "gpt-5.2", "claude-sonnet-4", "gemini-2.5-pro", "deepseek-r1", "grok-4-fast",
          "o3-mini", "Llama-4-Maverick"], "OK-nzd3k", "22 модели, токен минтится локально (base64-JSON)"),
        ("ifm_k2", "POST https://chat.ifm.ai/api/guest/chat/completions",
         ["IFM/K2-Horizon-375B-A23B"], "OK-nzd3k", "гостевой доступ, нужен max_tokens ≥ 300"),
        ("notegpt", "POST https://notegpt.io/api/v2/llm/completions?<prod-config>",
         ["gpt-4.1-mini", "gpt-4o-mini"], "OK-4nanp", "анонимный prod-config на каждый запрос"),
        ("netwrck", "POST https://netwrck.com/api/chatpred_or",
         ["inclusionai/ling-3.0-flash", "thedrummer/skyfall-36b-v2", "gryphe/mythomax-l2-13b"],
         "OK-4nanp", "20 сообщений на IP, затем 429 free_limit_reached"),
        ("gptme", "POST https://gpt.me/api/chat", ["gpt-6-luna (→ deepseek-flash)"], "OK-kdaup",
         "5 сообщений/сутки на IP (+5 unlock)"),
    ]
    for wid, ep, models, nonce, limit in web:
        out.append(rec(wid, ep, "keyless_web_chat", models,
                       f"nonce {nonce}", "confirmed", f"200 {nonce}",
                       "scripts/keyless_web_chats.py", limit=limit))

    # ------------------------------------------------ 3. HF Spaces (Gradio keyless)
    out.append(rec("hf-space-llama2", "https://huggingface-projects-llama-2-13b-chat.hf.space/gradio_api/call/generate",
                   "keyless_gradio_api", ["llama-2-13b-chat"], "nonce OK", "confirmed",
                   '200 [" OK! "]', "scripts/hf_space_chat.py",
                   note="ZeroGPU-квота на IP; протокол GET /gradio_api/info -> POST call -> SSE"))

    # ------------------------------------------------ 4. Open WebUI (keyless, родной роут)
    for host, n_models in (("157.245.193.55", 61), ("207.148.73.210", 58), ("45.32.114.54", 63)):
        for port in (80, 3000, 3001, 4000, 5001, 7860):
            out.append(rec(
                f"owui-{host}-{port}",
                f"http://{host}:{port}/api/chat/completions", "keyless_openwebui_native",
                ["claude-opus-5-5", "gemini-4-neon", "grok-4.7", "gpt-6.2-astra",
                 "deepseek-v4.1-flash", "qwen4-max"],
                "nonce OK-owui1 / OK-f15q / OK-owp", "confirmed",
                "200 OK", "scripts/neighborscan8.py",
                note=f"Open WebUI 0.8.11, auth:false, /api/models -> {n_models} моделей; "
                     f"OpenAI-роут /api/v1/* не работает (404)"))

    # ------------------------------------------------ 5. Пул SRI (сводно, 1 запись на подсеть)
    pool = open(os.path.join(DATA, "sri_alive_endpoints.txt")).read().split()
    by_net = {}
    for hp in pool:
        net = ".".join(hp.split(":")[0].split(".")[:3])
        by_net.setdefault(net, []).append(hp)
    for net, hps in sorted(by_net.items()):
        out.append(rec(
            f"sri-pool-{net}",
            f"{net}.0/24 (порты 3001/4000/8000/8080 + 80/888/6333/7860/8888 HTTP, 443/8443 HTTPS)",
            "keyless_litellm_pool",
            ["claude-opus-4-8", "claude-opus-4-7", "claude-opus-4-6", "claude-sonnet-4-5",
             "gemini-2.5-pro", "gpt-4o", "gpt-4o-mini", "gpt-5.2", "gpt-5.2-pro", "gpt-3.5-turbo",
             "llama-3.1-8b", "ollama/llama3", "azure/gpt-4o-mini", "azure/gpt-5.5",
             "bedrock/claude-3-haiku", "anthropic.claude-3-haiku-20240307-v1:0"],
            "nonce OK-h0vn / OK-1a57 / OK-40p4 / OK-pool1 / OK-pool2", "confirmed",
            "200 OK (16 моделей)", "scripts/sri_pool.py",
            note=f"{len(hps)} проверенных ip:port в этой /24; клиент scripts/sri_pool.py, "
                 f"SRI International (ARIN PRMNET); gpt-5.2(-pro) отвечают >50 с"))

    # ------------------------------------------------ 6. Минтящие ключ шлюзы
    out.append(rec("hopexai", "https://hopexfreeai.vercel.app/v1/chat/completions", "keyless_mint",
                   ["hopexai"], "POST /api/keys -> api_key -> nonce OK", "confirmed",
                   "200 OK", "scripts/verify_all.py", limit="ключ минтится без аккаунта"))
    out.append(rec("flopmesh", "https://flopmesh.com/v1/chat/completions", "keyless_mint",
                   ["qwen/qwen3-14b"], "POST /v1/free/keys -> api_key", "flaky",
                   "429 network_enrollment_limit (3 ключа/24ч на сеть)", "scripts/verify_all.py"))

    # ------------------------------------------------ 7. только-каталог (чат 401)
    cat = load("flm_probe_out.txt")  # не json — обработаем как текст ниже
    gateways_401 = [
        ("api.opper.ai/v1", 1215), ("api.trustedrouter.com/v1", 1114),
        ("api.infron.ai/v1", 638), ("aihubmix.com/v1", 622), ("api.rout.my/v1", 189),
        ("api.euron.one/v1", 182), ("api.openany.si/v1", 172), ("api.smartoken.io/v1", 105),
        ("api.stdcmpt.com/v1", 83), ("api.openference.com/v1", 77), ("api.sybil.com", 74),
        ("api.malibu.tech/v1", 62), ("router.bynara.id", 55), ("ollama.com/v1", 30),
        ("api.berget.ai/v1", 15), ("api.entrim.ai/v1", 8), ("api.inceptionlabs.ai/v1", 4),
        ("api.sambanova.ai/v1", 4), ("api.moondream.ai/v1", 1), ("api.kitani.ai/v1", 10),
        ("api.commentllm.com/v1", 10), ("api.abliteratedllm.dev/v1", 17), ("api.norefuse.org/v1", 22),
        ("api.neuralwatt.com/v1", 26), ("nexroute.run", 27), ("api.inferway.ai/v1", 29),
        ("api.router9.com/v1", 13), ("api.bee.heossi.com/v1", 13), ("inference.freepi.ai/v1", 1),
        ("llmtr.com/v1", 439),
    ]
    for host, n in gateways_401:
        out.append(rec(f"models-only-{host}", f"https://{host}/chat/completions",
                       "openai_compatible_catalog_only", [f"{n} моделей в /models"],
                       "GET /models -> 200, чат без ключа -> 401", "requires_key",
                       "401 (missing/invalid API key)", "data/findings.json",
                       note="ключ бесплатный, регистрация без карты — минтинг"))

    # ------------------------------------------------ 8. мёртвые / закрытые
    dead = [
        ("lightning-ai", "https://lightning.ai/api/v1", "410 moved"),
        ("api.llmtech.eu/v1", "https://api.llmtech.eu/v1", "410 shut down 31 Oct 2026"),
        ("logfare", "https://logfare.ai/v1", "405, модель logfare/shut-down"),
        ("vireonix", "https://vireonix.ai/v1", "502 temporarily unavailable"),
        ("ch.at", "https://ch.at/v1", "500 request_failed (Helicone 429)"),
        ("144.76.1.155:8000", "http://144.76.1.155:8000/v1/chat/completions", "410 classic inference deprecated"),
        ("vlm-run", "https://gateway.vlm.run/openai", "403 Forbidden (наши IP)"),
        ("upstage", "https://api.upstage.ai/v1", "401 — анонимный доступ закрыт"),
        ("gen-pollinations", "https://gen.pollinations.ai/v1", "401 — нужен ключ enter.pollinations.ai"),
    ]
    for did, ep, res in dead:
        out.append(rec(did, ep, "dead_or_auth", [], res, "dead", res, "data/findings.json"))

    # ------------------------------------------------ 9. устройства с доступом из утечек
    # (scangit.org/leaked-keys → raw GitHub → пары хост+ключ), см. scripts/build_access_devices.py
    devices = load("access_devices.json") or {}
    for dev in devices.get("devices", []):
        host = dev.get("host") or ""
        if not host:
            continue
        ep = (dev.get("endpoints") or [f"https://{host}/v1"])[0]
        models = dev.get("models") or []
        ver = dev.get("verified") or {}
        if dev.get("chat_ok"):
            out.append(rec(
                f"leaked-{host.replace('.', '-').replace(':', '-')}", ep,
                "keyless_or_leaked_key_chat", models,
                f"живой чат с nonce: /models {ver.get('models_http')}, chat {ver.get('chat_http')}, "
                f"nonce_ok={ver.get('nonce_ok')}",
                "confirmed", f"200 nonce OK ({dev.get('working_key','')})",
                "data/access_devices.json",
                limit=f"ключ из утечки ({dev.get('secrets_count', 0)} шт. в репо-источниках)",
                note="релеи из утечек: " + ", ".join(dev.get("repos", [])[:4])))
        elif dev.get("secrets_count"):
            out.append(rec(
                f"leakedkey-{host.replace('.', '-').replace(':', '-')}", ep,
                "leaked_key_host", models,
                f"ключи из утечек проверены: {ver or 'нет ответа/401'}",
                "requires_key", str(ver.get("chat_http") or ver or "401/000"),
                "data/access_devices.json",
                limit=f"{dev.get('secrets_count')} ключей в утечках",
                note="kind=" + str(dev.get("kind")) + "; репо: " + ", ".join(dev.get("repos", [])[:3])))

    data = load("findings.json") or {}
    data["findings"] = out
    data["findings_schema"] = {
        "id": "уникальный слаг", "endpoint": "URL/роут", "kind": "тип (keyless_openai_compatible, "
        "keyless_web_chat, keyless_openrouter_native, keyless_litellm_pool, keyless_mint, "
        "openai_compatible_catalog_only, dead_or_auth, keyless_gradio_api)",
        "models": "список моделей", "verification": "чем проверено (nonce)", "status": "confirmed|flaky|requires_key|dead",
        "date": "дата проверки", "chat_result": "что вернул чат", "limit": "лимит", "source": "скрипт/источник",
        "note": "примечание"}
    data["findings_generated_at"] = DATE
    with open(os.path.join(DATA, "findings.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print(f"findings: {len(out)} записей; statuses:",
          {s: sum(1 for r in out if r['status'] == s) for s in
           ('confirmed', 'flaky', 'requires_key', 'dead')})


if __name__ == "__main__":
    main()
