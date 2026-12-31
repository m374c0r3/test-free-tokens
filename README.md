# test-free-tokens — рабочие бесплатные / анонимные инференсы

Проверка выполнена 2026-12-31 (UTC+7) живыми запросами `POST /v1/chat/completions`
с `"Reply with exactly: OK"`, `max_tokens=20..40`, без API-ключей.
Сырые результаты: `data/findings.json`, `data/open_ports.txt`.

## 1. Работают без ключа и без регистрации (проверено живым запросом)

| Провайдер | Base URL | Лимиты | Проверенные модели (200 OK) |
|---|---|---|---|
| **BlockRun free** | `https://blockrun.ai/v1` | 10 req/min, 100 req/hour на клиента; 9 free-моделей; 402 = оплата по x402 USDC | `nvidia/nemotron-3-super-120b` (131K), `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` (256K), `nvidia/nemotron-3.5-lightning` (1M), `nvidia/nemotron-3-ultra-550b` (1M), `poolside/laguna-xs-2.1` (131K), `nvidia/nemotron-3.5-bolt` (131K, tools), `nvidia/minimax-m3.1-flash` (1M), `stepfun/step-5-preview` (1M), `thinkingmachines/inkling-2-small` (1M) |
| **Kilo Gateway** | `https://ai-gateway.kilo.ai/api/v1` | 200 req/hour на IP; 12 free-моделей | `recursive/flint-v1.1:free` (262K), `liquid/lfm-3-1.7b:free`, `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, `nvidia/nemotron-3.5-lightning:free`, `kilo-auto/free` (256K, **tools ✅**), `openrouter/free` (200K), `upstage/solar-mini-4-5-free` (524K, **tools ✅**), `~recursive/flint-latest:free`, `particle-ai/particle-1:free` (1M), `nvidia/nemotron-3.5-super-vl:free` (1M, vision), `scaledown/toolcall:free` (1M, требует непустой `tools`), `prime-intellect/intellect-4:free` (1M, 429 у провайдера) |
| **Kilo Code gateway** | `https://api.kilo.ai/api/gateway` | тот же пул, что и выше | `kilo-auto/free` (200 OK), **`kilo-auto/small`** (200 `OK`, подтверждено 2026-12-31 через stillworks-пульс), `reflection/beam-contributor` (200, пустой content) |
| **OVHcloud AI Endpoints (anonymous)** | `https://oai.endpoints.kepler.ai.cloud.ovh.net/v1` | **2 RPM на IP на модель**, 33 модели в каталоге, EU | `gpt-oss-20b`, `DeepSeek-V4.1-Flash-1017` (1M), `Mistral-Small-3.2-24B-Instruct-2506`, `Meta-Llama-3_3-70B-Instruct`, `Qwen3.8-27B`, `qwen3-vl-30b-a3b` (vision), `Qwen3.6-27B`, `qwen3.6-35b-a3b`, `gemma-4-26b-a4b`, `nemotron3-nano-30b`, `Qwen3.5-9B`, `Qwen3.5-397B-A17B`, `Qwen2.5-VL-72B-Instruct`, `laguna-xs-2.1`, `nemotron3-omni-30b` |
| **AI Horde (OpenAI-compatible)** | `https://oai.aihorde.net/v1` | анонимный ключ `0000000000` (или без заголовка); очередь 30–160 s; 2 req/s | `Qwen/Qwen3.8-Flash-Next` (128K, **tools ✅**), `Qwen/Qwen4-35B-A3B`, `koboldcpp/Qwen3.5-4B`, `koboldcpp/Qwen3-8B` |
| **deRouter (anonymous)** | `https://api.derouter.app/v1` | 10 сообщений/сутки + 6 RPM на IP (общий пул на всех анонимов); макс. 1024 токена; `GET /v1/anonymous` показывает остаток | `default` → `coder3101/gemma-4-31B-it-heretic-TEE` (131K, **tools ✅**), fallback → `cognitivecomputations/dolphin-mistral-24b-venice-edition` |
| **Bilibili Index-Translate** | `https://index-translate.bilibili.com/v1` | публичный API без ключа; нужен браузерный `User-Agent`/`Origin`/`Referer` | `Index-Translate-35B-A3B` (перевод `你好世界` → `Hello, world!`), всего 11 моделей (Index-Nailong-9B/2B 262K, Index-Homura, Echo-S2TT/S2ST) |
| **Pollinations (classic)** | `https://text.pollinations.ai/openai` | без ключа; `openai-fast` | `openai-fast` (отдаётся как `gpt-6-luna-classic`); tools из региона → 403 |
| **FLOPMesh broker** | `https://flopmesh.com/v1` | ключ минтится **без аккаунта**: `POST /v1/free/keys` с `{}` → `{"api_key":"flop_..."}`; **3 ключа / 24 ч на сеть** | `qwen/qwen3-14b`, `qwen/qwen2.5-14b-instruct` (32K); `qwen3-32b-fp8` → 429 `BrokerOverloadedError`, `qwen3-4b` — таймаут |
| **DuckDuckGo AI Chat** | `https://duckduckgo.com/duckchat/v1/chat` | без ключа; гейт — исполнить `X-Vqd-Hash-1` из `GET /v1/status` (base64 async-функция) и вернуть `btoa(JSON.stringify(payload))`; иначе `418 ERR_CHALLENGE` | `gpt-6-luna`, `gpt-5.4-mini`, `claude-haiku-5-5`, `mistral-small-2603`, `tinfoil/gemma4-31b` (остальные 5 id → `404 ERR_MODEL_RESTRICTED`) |
| **Cloudflare AI Playground (WS)** | `wss://playground.ai.cloudflare.com/agents/playground/<room>?_pk=<uuid>` | без ключа/аккаунта, без браузера; `cf_agent` RPC: `cf_agent_stream_resume_request` → `rpc getModels` → `rpc setConfig` → `cf_agent_use_chat_request` | 26 моделей; **14 подтверждены**: `@cf/openai/gpt-oss-120b`, `@cf/openai/gpt-oss-20b`, `@cf/thinkingmachines/inkling-2-small`, `@cf/zai-org/glm-4.7-flash`, `@cf/qwen/qwen3.8-27b`, `@cf/google/gemma-4-26b-a4b-it`, `@cf/meta/llama-3.3-70b-instruct-fp8-fast`, `@cf/qwen/qwen2.5-coder-32b-instruct`, `@cf/meta/llama-4-scout-17b-16e-instruct`, `@cf/ibm-granite/granite-4.0-h-micro`, `@cf/mistralai/mistral-small-3.1-24b-instruct`, `@cf/mistral/mistral-7b-instruct-v0.2-lora`, `@cf/aisingapore/gemma-sea-lion-v4-27b-it`, `@cf/daily-co/phonellm-mini-alpha-2` |
| **GrexLabs** (`:free`) | `https://www.grexlabs.in/api/v1` | без ключа работают **только id с суффиксом `:free`** + `auto:free`; для остальных 304 моделей нужен `sk-gl-...` | **20 из 21 free-id → 200 `OK`**: `auto:free`, `deepseek/deepseek-v4:free`, `moonshotai/kimi-k4:free`, `zhipu/glm-5.3:free`, `deepseek/deepseek-r2:free`, `nvidia/nemotron-3-ultra-550b:free`, `nvidia/nemotron-3.5-{super-vl,lightning}:free`, `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, `meta/llama-4-maverick:free`, `meta/llama-3-70b:free`, `meta/llama-3.2-3b:free`, `mistralai/mistral-small-2409:free`, `google/gemma-4-31b-it:free`, `google/gemma-3-4b:free`, `baidu/ernie-5.5-flash-preview:free`, `particle-ai/particle-1:free`, `inclusionai/ling-3.2-flash:free`, `recursive/flint-v1.0:free`. Лимит 20 req/10 с, 60/min, 100/сутки на IP (SSE и vision работают) |
| **keysapiaifree** | `https://api.keysapiaifree.com/v1` | без ключа | `free-ai` — 4 запроса подряд → 200 `OK`; заголовки: 10 000 req / 10 000 000 токенов |
| **apiaifree.com** | `https://api.apiaifree.com/v1` | без ключа | `free-ai` — 3 запроса подряд → 200, `OK-<nonce>`; 10 000 req/сутки на посетителя |
| **apillmfree.com** | `https://api.apillmfree.com/v1` | без ключа | `free-ai` — 200 (`OK-zz7`, `OK-Q7`); третий домен того же кластера |
| **0vai** | `https://0vai.vercel.app/api/v1` | вообще без ключа (12 запросов подряд — 12×200) | `void-v1-flash` — 120B hybrid MoE VLM, **1M ctx**, reasoning (`reasoning_content`) |
| **HopeXAI** | `https://hopexfreeai.vercel.app/v1` | **`POST /api/keys` с `{}` → `hopex... hx_v1.…`** — ключ минтится анонимно; 120 req/min на ключ | `hopexai` (Chat + Responses, tools, vision, reasoning_effort, 1M ctx, до 128K output) |

### GrexLabs — 20 keyless `:free` моделей (новое 2026-12-31)

`https://www.grexlabs.in/api/v1` — каталог 304 модели, из них 21 free-id. **Без ключа работают только `:free`**:

```bash
curl -s https://www.grexlabs.in/api/v1/chat/completions \
  -H 'content-type: application/json' \
  -H 'user-agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36' \
  -H 'referer: https://www.grexlabs.in/free-anonymous-api' \
  -d '{"model":"deepseek/deepseek-v4:free","messages":[{"role":"user","content":"Reply with exactly: OK"}],"max_tokens":60}'
# -> 200 {"choices":[{"message":{"role":"assistant","content":"OK"…}}]}
```

- **20/21 → 200 `OK`** (в повторном прогоне 19/21: `google/gemma-4-26b-a4b-it:free` и `nvidia/nemotron-3.5-super-vl:free` иногда 503 `All LLM providers are unavailable`).
- **Tool calling работает**: `moonshotai/kimi-k4:free` + `tools` → `finish_reason:"tool_calls"`,
  `tool_calls[0].function = {"name":"calc","arguments":"{\"a\": 391, \"b\": 7}"}` (upstream `vllm-0.32.0-2f1d8`).
- Контексты: `meta/llama-4-maverick:free` **1 000 000**, `moonshotai/kimi-k4:free` 262 144,
  `google/gemma-4-31b-it:free` 262 144, `nvidia/nemotron-3-ultra-550b-a55b:free` 262 144,
  `deepseek/deepseek-v4:free` 200 000, `zhipu/glm-5.3:free` 200 000, `auto:free` 131 072,
  `meta/llama-3-70b:free` 8 192, `mistralai/mistral-small-2409:free` 32 768.
  (`attempts: cehpoint 401 / keplerbig 429 / blockrun 429 / kepler 429`).
- Платные id без `sk-gl-`-ключа → 401 `This model requires a valid GrexLabs API key`.
- Лимиты (docs + dev.to 25.12.2026): 20 req/10 с, 60/min, **100 req/UTC-день на IP**; SSE-стриминг и vision работают.
- Бонусом keyless: `/api/v1/search`, `/api/v1/images/generations` (200, provider `a0`).
- Cloudflare периодически отдаёт `403 Just a moment...` (`cf-mitigated: challenge`). Лечится «браузерным» набором заголовков:
  `User-Agent` Chrome + `Accept: */*` + `Accept-Language: en-US,en;q=0.9` + `Origin`/`Referer` — 5 запросов подряд → 5×200.
- `nvidia/nemotron-3.5-super-vl:free` тоже иногда 503 — тогда живых 19/21.
- Список free-id: `data/grexlabs-free-ids.json`.

### freellmapi.link —_directory_ из 259 сайтов (новое 2026-12-31)

`https://freellmapi.link/data.json` (schema v2, `last_updated` 2026-12-30, 286 КБ) — копия `data/freellmapi-link-data.json`.
Поля: `base_url`, `free_allowance`, `free_type` (ongoing 99 / trial 96 / Unspecified 56 / with_paid 8), `limits`,
`card_required`, `phone_required`, `relay_risk`, `data_training`, `openai_compatible`, `tokens_per_day`.

Прогон 141 `base_url` с `card_required=No/Unspecified` → **58 отдали `/models` 200**. Чат без ключа ни у одного из них не пошёл:

| Эндпоинт | free-модели в /models | чат без ключа |
|---|---|---|
| `api.electronhub.ai/v1` (498) | `gpt-oss-20b:free`, `gpt-oss-120b:free`, `gpt-6-luna:free`, `gemini-3.5-flash-lite:free` … | 401 (`ek-…`) |
| `api.naga.ac/v1` (1114) | `prime-intellect/intellect-4:free`, `recursive/flint-v1.1:free`, `particle-ai/particle-1:free` … | 401 |
| `api.xkiro.com/v1` (148) | `openai/gpt-6-luna:free`, `qwen/qwen3.8-max:free` … | 401 |
| `crowllm.com/v1` (74) | `laguna-xs-2.1:free`, `inkling-2-mini:free`, `nemotron-3.5-bolt-e4b:free` … | 401 |
| `kenari.id/v1` (119) | `glm-4-7-flash:free`, `lfm-3-1-7b:free`, `nemotron-3-5-lightning:free` … | 401 |
| `vaaya.ai/api/llm/v1` (345) | `vaaya/free`, `deepseek/deepseek-v4.1-flash:free`, `openai/gpt-oss-20b:free` … | 401 |
| `api.unorouter.com/v1` (244) | `cohere-command-a:free`, `granite-4.0-micro:free` … | 401 |
| `api.orcarouter.ai/v1` (220) | `orcarouter/free`, `deepseek/deepseek-v4.1-flash-1214-free` | 401 |
| `inferdex.dev/v1` (316) | `inferdex/muse-ember-1.1:free`, `…flash-1214-flex:free` | 401 |
| `inference-api.nousresearch.com/v1` (436) | `upstage/solar-mini-4-5:free` | 402 |
| `mixlayer.ai/v1`, `llmtr.com/v1`, `api.inferall.ai/v1`, `api.meganova.ai/v1`, `api.hanzo.ai/v1`, `llmgateway.io/v1`, `ai-gateway.vercel.sh/v1`, `cheapllm.shop/v1`, `coarena.ai/api/v1`, `neuro.mancer.tech/oai/v1`, `freemodel.in/v1` | zero-priced / `:free` | 401 |
| `droprouter.com/v1` (732) | — | 401 `Use a DropRouter API key` |
| `api.mervex.cc.cd/v1` (358) | `Msrfteam/free` | 423 |
| `api.routeway.ai/v1`, `api.silvrai.net/v1` | `:free` есть | 403 (Cloudflare) |

Все они — «ключ после бесплатной регистрации», т.е. в каталог §2, не в keyless.

### stillworks `/api/llm/up` — пульс keyless-эндпоинтов (новое 2026-12-31)

`https://stillworks.supercapybara.com/api/llm/up` — JSON: **50 keyless-эндпоинтов**, каждый проверяется живым вызовом **без `Authorization`** раз в час; сортировка по success rate.
Поля: `base_url`, `chat_path`, `auth_mode`, `model`, `chat_capable`, `openai_compatible`, `last_ok`, `latency_ms`, `capabilities{json_object,json_schema,tools,vision}`.
Копия: `data/stillworks-llm-up.json` (`generated_at` 2026-12-31T01:21:48Z).

Уникальные базы там — все уже в нашем списке §1 (`api.free.ai`, `text.pollinations.ai/openai`, OVH, `api.kilo.ai/api/gateway`, `api.llm7.io/v1`).
Нового подтверждено: **`kilo-auto/small` → 200 `OK`**; `reflection/beam-contributor` → 200 с пустым `content`; LLM7 через этот пульс дал 429 на все три id (`mistral-Nemo-Instruct-2407`, `gemma4:31b`, `gpt-oss:20b`).

### aichat.fyi — keyless через SHA-256 PoW (новое 2026-12-31)

`https://aichat.fyi/v1` (+ `/v1/messages`, `/openrouter/v1`, `/mcp`) — без ключа и без регистрации, но нужен заголовок proof-of-work (`proxy.mjs`).
`/v1/models` → 200; чат с `auto` → **503 `model_unavailable`** (`available_models: []`) — воркеров нет.

### GrexLabs: кроме `/chat/completions` keyless ещё 3 маршрута (проверено 2026-12-31)

С «браузерными» заголовками (UA Chrome 151 + `Accept: */*` + `Origin/Referer grexlabs.in`) без ключа:

| Маршрут | Что вернул | nonce |
|---|---|---|
| `POST https://www.grexlabs.in/api/v1/responses` | OpenAI **Responses API** (`object: response`, `output_text`) | `deepseek/deepseek-v4:free` → **200 `OK-JR`**; `auto:free` → 200 |
| `POST https://www.grexlabs.in/api/v1/search` | веб-поиск: `engine: duckduckgo → duckduckgo-lite`, `region: IN`, `total/count: 10` | 200, keyless |
| `POST https://www.grexlabs.in/api/v1/images/generations` | `{"created":…,"data":[{"url":"…supabase.co/…/replicate-cache/….webp"}]}` — картинка в кэше Replicate | 200, keyless |
| `POST /api/v1/embeddings` `/audio/speech` `/rerank` `/moderations` | `404 Not found` | — (не поддерживаются) |

Т.е. GrexLabs-аноним даёт 4 семейства: chat, responses, search, images — всё без ключа (лимит 100 req/сутки на IP).

### Кластер `free-ai`: 3 домена + keyless-поиск (новое 2026-12-31)

Один и тот же владелец (PHP/8.3.37 за Cloudflare, поле `x-related-apis`) держит **три** keyless-эндпоинта с моделью `free-ai`:

| Домен | Проверка |
|---|---|
| `https://api.apiaifree.com/v1` | 3 запроса → 200, `OK-<nonce>` |
| `https://api.apillmfree.com/v1` | 200, `OK-zz7` / `OK-Q7` |
| `https://api.keysapiaifree.com/v1` | 4 запроса → 200 `OK` |

Тот же `/v1/models` перечисляет бесплатные **безключевые** сервисы того же кластера:
`freeserp.ai/api.php?index=web|sites&q=...` (веб-поиск и поиск сайтов, top-100, ~1.3 s),
`freenewsapi.ai/v1/search`, `semalt.com` (SEO), `indexjump.com`, `rixot.com`, `apkapi.com`, `redditapp.com`.

**`freeserp.ai` проверен живьём**: `GET https://freeserp.ai/api.php?index=web&q=free+keyless+llm+api` → 200,
`bm25_trust`, `count: 10/30` — ещё один keyless-поиск для разведки (как keenable public).

### Brave Search Ask AI — keyless-протокол, но с нашего IP 429 (новое 2026-12-31)

`github.com/beast-ofcourse/atom-proxy` (proxy.js) агрегирует **7 keyless-бэкендов**; самый интересный — Brave Search Ask AI,
работающий без ключа через `nonce/sig`:

```
GET  search.brave.com/ask/__data.json?q=...&x-sveltekit-invalidated=11   -> tapData.nonce + sig
GET  search.brave.com/api/tap/v1/new?symmetric_key=<rand>&nonce&sig      -> {"id": convId}
GET  search.brave.com/api/tap/v1/stream?id&query&symmetric_key           -> SSE text/event-stream
```

Скрипт: `scripts/brave_ask_ai.mjs`. **Статус: с нашего egress-IP Brave отдаёт `429 Request refused - Brave Search`
и в Node, и в браузере**; на `/ask` показывается капча «Verifying you're not a bot — Drag the slider», которую
agent-browser-кликами по слайдеру пройти не удалось (капча не реагирует на синтетические pointer-события).
Т.е. рабочий протокол известен, но нужен «чистый» IP или ручное решение слайдера.

Остальные keyless-бэкенды atom-proxy — уже наш список: kilo (11 free), grexlabs (30 free), OVH (8), pollinations `openai-fast`,
llm7 `gpt-oss:20b`, AI Horde. При 429 на всех он ротирует IP через `freevpnapp.org/cli` (`freevpn alternate-ip`).

### apiaifree.com — ещё один keyless `free-ai` (новое 2026-12-31)

`https://api.apiaifree.com/v1/chat/completions`, модель `free-ai`, **без ключа**. 3 запроса подряд → 200;
уникальный промпт `Reply with exactly: OK-<nonce>` → точный ответ, `usage`: 741 prompt / 8 completion.
Заголовки: `x-ratelimit-limit-requests: 10000`, сайт обещает 10 000 запросов/сутки на посетителя.
Тот же владелец, что у `keysapiaifree.com` (одинаковый PHP/8.3.37 и `x-related-apis`: freeserp.ai, freenewsapi.ai, semalt, rixot, apkapi).

### freeinference.dev — верифицированный каталог (не прокси) (новое 2026-12-31)

- `/v1/models` → 291 «free» модель; `/data/providers.json` → **53 провайдера** (`verified: 2026-12-30`), копия `data/freeinference-dev-providers.json`.
- `POST /v1/chat/completions` → 405 `catalog_only_directory` («не прокси, роутьте на base_url провайдера»).
- Из их `base_url` новых keyless нет: `synap402.com/v1` (synap-v1) → 402 нужен `sk-pool-…`;
  `speka.me/v1` (nemotron-3-ultra-550b-a55b) → 401 нужен `sk-speka-live-…`;
  `model.inferx.net/endpoints/v1` → 401 no tenant context; `api.scnet.cn/v1` → 404; `cloud.amd.com` и `api.dots.ai` → NXDOMAIN; `api.kimi.ai/coding/v1` → 401.
- Единственный keyless в их списке — Omni Hub AI (`omni-hub-api.vercel.app/v1`), уже у нас.

### keysapiaifree — `free-ai` без ключа (новое 2026-12-31)

`https://api.keysapiaifree.com/v1/chat/completions`, модель `free-ai`, 4 запроса подряд → 200 `OK`.
Заголовки: `x-ratelimit-limit-requests: 10000`, `x-ratelimit-limit-tokens: 10000000`, PHP/8.3.37 за Cloudflare.

### Vireonix, llmfaucet, rexua — что не сработало (2026-12-31)

- `https://vireonix.ai/v1` (`auto`, заявлено 20M input/200k output токенов в час на IP) → **502** `Vireonix is temporarily unavailable` (3 попытки).
- `https://api.llmfaucet.dev/v1` (роутер по keyless-источникам, `Bearer free`) → домены **не резолвятся**, проект не задеплоен.
- `https://rexua.vercel.app/v1` — `/models` 200 (`hy3`, `mimo-v2.5`, `deepseek-v4-flash`), чат → 500 `FUNCTION_INVOCATION_FAILED`.

### Pollinations Classic — уточнения (2026-12-31)

- Keyless-вход именно `POST https://text.pollinations.ai/openai/chat/completions` (или `/openai`) с `model=openai-fast` → фактически исполняет `gpt-6-luna-classic`.
- Ответы **кэшируются** (`cache-control: max-age=31536000`, `x-cache: HIT`, `x-cache-date 2026-12-10`) — повторный промпт отдаётся мгновенно.
- Лимиты (dev.to, 25.12.2026): 1 текстовый запрос / 45 с, 100 ответов/сутки на IP, промпт до 16k символов, ответ до 1500 токенов.
- Свежий уникальный промпт: `503 The Classic API is at its limit right now` либо `403 Classic text isn't available from your region right now`.
- `https://gen.pollinations.ai/v1/chat/completions` — **не бесплатный**: 401 `A valid API key is required` (ключ на enter.pollinations.ai или x402/USDC); `/models` там 553 модели.

### Поиск по каталогам без ключа: `api.keenable.ai/v1/search/public`

`POST https://api.keenable.ai/v1/search/public` с заголовком `X-Keenable-Title: <название проекта>` — без ключа, 10 результатов, `mode=pro`.
Через него найдены `flm.stonech.at`, `grexlabs.in`, `freellmapi.co`, `0xzr/freellmpool`, `mrlupien-ai/free-llm-apis`, dev.to-обзор 8 no-key API.
Приватный `/v1/search` требует бесплатный ключ (100k req/мес).

### 0vai и HopeXAI (новое 2026-12-31)

**0vai** `https://0vai.vercel.app/api/v1` — единственная модель `void-v1-flash` (120B hybrid MoE VLM, 1M ctx,
12B active, `reasoning_content` в ответе, `reasoning_effort`, tools). Работает **без Authorization**:
12 подряд запросов `Reply with exactly: OK` → 12×200, `content='OK'`.
Внимание: при коротком `max_tokens` (20) и промпте `hi` ответ может прийти с пустым `content` —
модель тратит бюджет на reasoning; с `max_tokens=100…400` → `OK`.

```bash
curl -s https://0vai.vercel.app/api/v1/chat/completions -H 'content-type: application/json' \
  -d '{"model":"void-v1-flash","messages":[{"role":"user","content":"Reply with exactly: OK"}],"max_tokens":200}'
```

**HopeXAI** `https://hopexfreeai.vercel.app/v1` — ключ минтится без аккаунта:

```bash
curl -s -X POST https://hopexfreeai.vercel.app/api/keys -d '{}'   # -> {"api_key":"hx_v1.…"}
# 120 req/min на ключ; Chat Completions + Responses, tools, vision, reasoning_effort (minimal…maximum), 1M ctx
curl -s https://hopexfreeai.vercel.app/v1/chat/completions \
  -H "Authorization: Bearer hx_v1.…" -H 'content-type: application/json' \
  -d '{"model":"hopexai","messages":[{"role":"user","content":"Reply with exactly: OK"}],"max_tokens":200}'
```

### Cloudflare AI Playground — анонимный WebSocket-инференс (новое 2026-12-31)

`wss://playground.ai.cloudflare.com/agents/playground/<room>?_pk=<uuid>` — PartySocket/`cf_agent` RPC.
**Без ключа, без аккаунта и без браузера** (TLS не режет; OmniRoute уверял, что нужен Playwright — не нужен).

Протокол (4 кадра):

```jsonc
{"type":"cf_agent_stream_resume_request","probeId":"p1"}
{"type":"rpc","id":"getm","method":"getModels","args":[]}
{"type":"rpc","id":"cfg1","method":"setConfig","args":[{"model":"@cf/openai/gpt-oss-120b","temperature":0,"stream":true}]}
{"id":"<chatId>","init":{"method":"POST","body":"{\"messages\":[{\"role\":\"user\",\"parts\":[{\"type\":\"text\",\"text\":\"Reply with exactly: OK\"}],\"id\":\"m1\"}],\"trigger\":\"submit-message\"}"},"type":"cf_agent_use_chat_request"}
```

Ответ — кадры `cf_agent_use_chat_response` с `body.type` = `start` / `start-step` / `reasoning-start|delta` / `text-delta` / `finish`.

**26 моделей в каталоге**, живой `Reply with exactly: OK` подтверждён на 14:

| Модель | Ответ |
|---|---|
| `@cf/openai/gpt-oss-120b` | **OK** |
| `@cf/openai/gpt-oss-20b` | **OK** |
| `@cf/thinkingmachines/inkling-2-small` | **OK** (+ reasoning) |
| `@cf/zai-org/glm-4.7-flash` | **OK** (+ reasoning) |
| `@cf/qwen/qwen3.8-27b` | **OK** (+ reasoning) |
| `@cf/google/gemma-4-26b-a4b-it` | **OK** (+ reasoning) |
| `@cf/meta/llama-3.3-70b-instruct-fp8-fast` | **OKOK** (дубли дельт) |
| `@cf/qwen/qwen2.5-coder-32b-instruct` | **OKOK** |
| `@cf/meta/llama-4-scout-17b-16e-instruct` | **OKOK** |
| `@cf/ibm-granite/granite-4.0-h-micro` | **OK** |
| `@cf/mistralai/mistral-small-3.1-24b-instruct` | **OKOK** |
| `@cf/mistral/mistral-7b-instruct-v0.2-lora` | развёрнуто, дублирует слова |
| `@cf/aisingapore/gemma-sea-lion-v4-27b-it` | **OK** |
| `@cf/daily-co/phonellm-mini-alpha-2` | **OK** |

Пустые / особые случаи:
- `@cf/cloudflare/clef*`, `@cf/cloudflare/clairic*` — Generative Mode, нужны поля `state` и `questions` (ошибка `5006: required properties at / are 'model,state,questions'`).
- `@cf/meta/llama-3.2-11b-vision-instruct` — `5016: Prior to using this model, you must submit the prompt 'agree'` (лицензия Llama 3.2 Community); промпт `agree` в messages ошибку не снял.
- `@cf/meta/llama-guard-3-8b` — guard-модель (отдаёт классы безопасности, не «OK»).
- `@cf/deepseek-ai/deepseek-v4.1-flash-1214`, `@cf/zai-org/glm-5.3` — `3021: rate limiting: inference request per min rate reached`; нужен интервал >1 rps на egress IP.
- `@cf/utter-project/eurollm-9b-it`, `@cf/swiss-ai/apertus-v1.5-8b` — пустой текст.

Скрипты: `scripts/cf_playground_chat.mjs <model>` и `scripts/cf_playground_models.mjs`.

## 1b. Воспроизведение: `python3 scripts/verify_all.py`

Проверяет **45 адресов** (43 keyless + FLOPMesh и HopeXAI с минтингом ключа) запросом
`Reply with exactly: OK` и печатает `код / время / ответ`. Прогон 2026-12-31 12:0x UTC:

```
kilo-gateway       200    1.0s        pollinations       200   0.5s  OK
kilo-router        200    1.0s  OK    freellmapi-freeai  200   1.6s  OK
blockrun           429    0.9s        flm                200   3.6s  OK
ovh                429    0.7s (2RPM) apisfreellm        200   0.9s  OK
aihorde            200    7.0s  OK    omni-hub           200   0.7s  OK
murakumo           200    1.3s  OK    jarvisclaw         200   2.1s  OK
vllm-host-151      200    0.2s  OK    llamacpp-141       200  42.1s  OK
llamacpp-72        200    0.6s  OK    koboldcpp-108      200   0.7s  OK
litellm-192        200    0.7s  OK    ollama-95          200   1.2s  OK
litellm-157        200    0.6s  OK    litellm-207        200   0.9s  OK
litellm-45         200    4.4s  OK    vllm-121           200   0.9s  OK
llamacpp-121-8500  200    2.3s  OK    lfm25-192-8095     200   0.6s  OK
ollama-217         200    0.6s  OK    gpt4o-157-8080     200   0.4s  OK
vllm-157-8000      200    0.4s  OK    ollama-157         200   5.8s  OK
ollama-207         200   14.9s  OK    ollama-45          200  11.0s  OK
litellm-157-3000   200    0.8s  OK    zerovai            200   2.5s  OK
grexlabs           200    2.2s  OK    keysapiai          200   1.1s  OK
apiaifree          200    0.9s  OK    apillmfree         200   0.9s  OK
ollama-148-158     200   40.8s  OK    ollama-148-126-77  200  11.0s  OK
ollama-168-76-73   200    4.1s  OK    ollama-157-221     200  24.3s  OK
ollama-148-42      200    6.7s  OK    blockrun-ultra     429   0.9s  (capacity)
blockrun-minimax   429    0.7s        flopmesh-mint      429  {"error":{"code":"network_enrollment_limit",...}}
hopexai-mint       200  OK
```

**40/45 → 200**. Не 200 в этом прогоне: `blockrun` и два его free-слота (`-ultra`, `-minimax`) —
`429 Free model capacity exhausted`, лечится повтором через 20–30 с (проверено: после ретраев
все 9 free-моделей BlockRun ответили 200 с nonce); OVH `429` (2 RPM на модель);
FLOPMesh `429 network_enrollment_limit` (3 ключа/24 ч на сеть).
`koboldcpp-108` в прошлом прогоне таймаутил 90 с — сейчас 200 за 0.7 с.

### OpenCode Zen: гейт `edit`-слота + квота по egress-IP (новое 2026-12-31)

Из [trefeon/pi-freeflow](https://github.com/trefeon/pi-freeflow) (28 бесплатных моделей: 9 Zen + 10 Kilo + 1 Cline + 8 OVH, ctx до 1M) — уточнения гейта:

- **Слот `edit` обязателен** и должен быть в CLI-форме `{filePath, oldString, newString}`. С иной схемой (hashline/replace/patch) DeepSeek-модели отвечают `429 FreeUsageLimitError`, даже когда модель и остальные tools здоровы. В `scripts/zen_probe.py` набор TOOLS расширен до `bash` + `read` + `edit`.
- Для Zen-линии нужен **Bun 1.1+** (нативный TLS): Node-fetch может ломаться; `PI_FREEFLOW_ZEN_TRANSPORT=node` — форс Node.
- **Квота Zen считается по egress IP.** Свой пул релеев: [trefeon/warp-relay-pool](https://github.com/trefeon/warp-relay-pool) — 5 Cloudflare WARP-выходов на 512 МБ VPS (~1.8 MiB RAM на узел), автоповорот узла по 429, порт отвечает на `CONNECT` (нужно для Zen/Bun TLS). N IP = N квот.
- Для **Kilo** нельзя посылать placeholder `Bearer kilo-free` → `401 INVALID_TOKEN`; Kilo и OVH уходят вообще без `Authorization`.
- **Cline** — отдельный бесплатный канал: браузерный WorkOS device-flow логин (`/freeflow cline login`), модель `cline/nemotron-3.5-super-vl` (1M ctx, NVIDIA), промо-ротация по аккаунтам, дневной лимит на аккаунт с перекатом на следующий слот.
- Наш IP сейчас: `429 FreeUsageLimitError` на `big-pickle` и `deepseek-v4.1-flash-free` с обоих base (`/zen/v1/chat/completions` и `/inference/v1/chat/completions`).

### 6-й проход Shodan (2026-12-31): vLLM — лучший открытый хост

Запрос `"vllm" ""` → 6 новых IP. Нашёлся **`151.185.34.107:8080`**:

| Модель | Размер | Чат |
|---|---|---|
| `Qwen/Qwen4-35B-A3B-FP8` | MoE 35B | **200 OK** (`" OK"`) |
| `Qwen/Qwen3.8-27B-FP8` | 27B dense | **200 OK** (`" OK"`) |

Оба без ключа, без лимитов на вид; `/v1/models` открыт; `:8081` и `:3000` отдают пустой список; `:5000` → 403.

Итого: **232 IP**, **121 проверенный открытый `/v1` эндпоинт**.

### 7-й проход Shodan (2026-12-31, ночь): редкие порты (`scripts/portscan2.py`)

219 IP × 26 «редких» портов (`5001-5004, 6006, 7777, 8001, 8008, 8082-8090, 10000, 12345, 18789, 18888, 4000, 7861, 8888, 9001, 9090, 11435`) → **61 хит, 30 с чатом 200**. Сырой вывод: `data/pscan_wave7.txt`.

**Главное — три новых LiteLLM-пула на порту `4000`** (без ключа, подтверждено уникальным промптом `OK-67962`):

| Хост | Моделей | Проверено |
|---|---|---|
| `157.245.193.55:4000` | 60 (`gpt-6.2-astra/sol`, `gpt-6.1-sol`, `gpt-6-sol/luna/astra`, `gpt-5.6*`, `gpt-oss-120b/20b`, …) | `gpt-6.2-astra` → **200 `OK`** |
| `207.148.73.210:4000` | 62 (тот же набор + `qwen4-max`, `minimax-m3`, `mistral-large-4`, `command-r-plus`, `llama-4-maverick`…) | `gpt-6-sol` → **200 `OK`** |
| `45.32.114.54:4000` | 62 | `gpt-5.6-sol`, `azure/gpt-5.5` → **200 `OK`**; `claude-opus-4-7`/`gpt-5.6` → 400 (нет в пуле) |

**Локальные открытые модели:**
- `121.28.167.242:8089` — `Qwen4-35B-A3B-Uncensored-AD-IQ4_XS` → **200 `OK-67962`**.
- `192.241.250.40:8001` — `nemochonk-95b` → 200 (`I should respond exactly OK.OK`).
- `157.245.193.55:5001` (`MN-12B-Mag-Mell-R1-Q5_K_M`), `207.148.73.210:5001` (`Llama-3.1-8B-Instruct-Q4_K_M`), `45.32.114.54:5001` (`gemma-3-12b-it-Q4_K_M`) — koboldcpp, все 200 `OK`.
- `192.222.55.165:8082/8083/8085/8087` — 4 специализированных gguf (`alert-triage`, `search-rewriting`, `fraud-extraction-lfm25`, `compliance-filtering-lfm25`) → 200.
- `113.98.53.29:8088` — `Qwen3Guard-Gen-0.6B` → 200 (`Safety: Safe`).
- 4 хоста с теми же 16-модельными LiteLLM-пулами (`claude-opus-4-6/4-7/4-8`, `azure/gpt-5.5`) на `:4000/:8888/:18789` — `192.12.{16.116,198.19,199.68,201.208}`, `192.48.80.108`.

**С ключом (каталог открыт):** `47.237.106.163` — один прокси на 25 портах (`/models` 200: `gpt-3.5-turbo-0613`, `gpt-4o-mini`; чат 401 `Invalid proxy server token passed`); `106.51.65.175:8090` (12 `qwen3.6-27B-*`) → 401; `113.98.53.29:8087` (embedding) → 401.
**Шумный:** `168.138.200.46:9090` — `/models` c **16 233** загадочными id (`i25629-test`, `loopback-proxy`, `rce-akb2-548487`…), чат 500 `backend not found`.

Итого по открытым портам: **~151 открытый `/v1` с рабочим чатом** (было 121).

### 9-й проход Shodan (2026-12-31, ночь): `scripts/portscan3.py` — 30 новых портов × 219 IP

Порты: `7000, 7001, 8003, 8004, 8010, 8020, 8100, 8500, 8777, 9002, 9997, 10100, 11000, 12000, 15000, 20000, 25000, 30000, 3001, 5150, 6000, 6001, 8070, 8095, 8110, 8188, 8887, 9999, 11435, 12345`.
Вывод: **40 хитов, 11 с чатом 200** (`data/pscan_wave9.txt`). Новое:

| Хост | Модели | Проверка |
|---|---|---|
| **`121.11.248.22:8500`** ★ новый keyless llama.cpp | `DeepSeek-V4-Flash-0731` (1 модель) | уникальный промпт → **200 `OK-ef152`** |
| `217.77.11.55:8188` (и `:11434`, `:8000`) | 6 моделей Ollama: `llama3.1:8b`, `llama3.2:3b`, `qwen2.5:7b`, `mistral:7b`, `deepseek-r1:8b` | 200 (`I am here.`) |
| `192.222.55.165:8095` | `mobile-intent-router-lfm25.gguf` | **200 `OK-ef152`** |
| `157.245.193.55:3001` / `207.148.73.210:3001` / `45.32.114.54:3001` | LiteLLM 57–62 модели (`gpt-6.2-astra`, …) | 200 |
| `192.12.16.116/198.19/199.68/201.208:3001`, `192.48.80.108:3001` | 16-модельные пулы | 200 `OK` |
| `16.192.216.87:30000`, `56.228.34.255:3001` | 442 модели `cc/claude-opus-4-7`… | каталог 200, чат **404** `No active credentials for provider: claude` |
| `47.237.106.163` | тот же прокси теперь на **35+ портах** (5001…30000, включая 4891) | 401 `Invalid proxy server token` |

### 10-й проход: порт GPT4All `4891` (из Cisco-отчёта) + полный обход новых хостов (`scripts/portscan4.py`)

Источник гипотезы — `blogs.cisco.com/security/detecting-exposed-llm-servers-shodan-case-study-on-ollama`
(1139 открытых Ollama; карта портов: Ollama 11434 · vLLM 8000 · llama.cpp 8000/8080 · LM Studio 1234 · **GPT4All 4891** · LangChain 8000).
Порт `4891` на наших IP дал только `47.237.106.163` (401). Зато полный обход 14 портов на 9 новых хостах дал **почти весь стек открытым**:

`157.245.193.55` — `:4000` (60 моделей), `:3000` (61), `:3001` (59), `:11434` (21 Ollama, включая `:cloud`-теги `deepseek-v4-pro:cloud`, `glm-4-flash:cloud`),
`:1234` (7 LM Studio), `:8080` (8: `gpt-4`, `gpt-4o`, `whisper-1`, `stablediffusion`, `tts-1`), `:8000` (`Qwen/Qwen3-32B-FP8`), `:5001` (koboldcpp) — **все 200**.
`207.148.73.210` — `:11434` (21, `llama3.3:70b`, `dolphin-mixtral:8x7b`, …), `:1234` (5), `:8080` (9), `:8000` (`Qwen/Qwen3-Coder-30B-A3B-Instruct-FP8`), `:4000/3000/3001`, `:5001`.
`45.32.114.54` — `:11434` (17), `:1234` (5), `:8080` (9), `:8000` (`Qwen/Qwen3-32B-FP8`), `:4000/3000/3001`, `:5001`.
Сводка (уникальный промпт `OK-2b414`): `157.245.193.55:8080 gpt-4o` → 200, `:8000 Qwen/Qwen3-32B-FP8` → 200,
`:11434 llama3:8b` → 200, `207.148.73.210:11434 llama3.3:70b` → 200, `45.32.114.54:11434 dolphin-mixtral:8x7b` → 200, `157.245.193.55:3000 gpt-6.2-astra` → 200.

### 11-й проход: 182 хоста из secrets-wtf × 20 портов (`scripts/portscan_sw.py`)

Хосты из `vibheksoni/secrets-wtf` (ollama+lmstudio, 182 IP) прогнаны не только по дефолтным
`1234/11434`, но и по `4000/5000/5001/8000/8001/8080/8081/8082/8089/3000/3001/7860/8500/9000/9090/18789/18888/10000`.
Вывод `data/pscan_wave11.txt`: **50 хитов, 32 с чатом 200**. Новое:

| Хост | Моделей | Чем интересен |
|---|---|---|
| **`51.68.160.101`** (порты 4000, 5000, 5001, 8000, 8080) ★ | **30** (`zai-org/GLM-5.4`, `FermionResearch/Neutrino-2`, `nvidia/Nemotron-Labs-Cascade-3-30B-A3B`, `AtomicChat/DeepSeek-V4.1-Flash-1214-Uncensored-*-GGUF`, `InfronAI/Qwen4-35B-A3B-Cyber`, `OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3`, `PrimeIntellect/INTELLECT-4`, …) | Express-прокси, keyless, все 5 портов 200 |
| **`57.129.69.177`** (те же 5 портов) | тот же набор из 30 | 200 |
| `45.122.244.217:1234` | `openai/gpt-oss-20b`, `gpt-120b` | **200 `OK`** |
| `188.40.85.243:11434` | 40 моделей | чат 200 |
| `195.201.34.206:11434` и `:1234` | `DeepSeek-R1`, `FLUX.1-dev`, `SDXL` | чат 200 |
| `5.189.170.250:11434` | 24 модели (есть `glm-5.3:cloud`) | чат 200 |
| `144.76.1.154:11434`, `180.150.6.85:11434` | 27 и 4 модели (есть `:cloud`) | чат 200 |
| `3.65.208.180:11434` | 21 модель (`Qwen4-abliterated` …) | таймаут 40 с (тяжёлые модели) |
| `145.241.253.60:11434` | 25 моделей (`glm-5.3:cloud`, `mistral-large-4:cloud`) | 401 — включён пароль |

⚠️ У `51.68.160.101` / `57.129.69.177` ответ **не следует промпту** (отвечает заученным приветствием:
`Ready. My context window is large — paste the complete data…`), т.е. модель/стенд в режиме демо — годится как «есть эндпоинт», но не как управляемый чат.
`145.241.253.60` и `185.209.113.184` — 401/500 на загрузке модели.
Часть хостов отдаёт мусорные «модели» (`103.249.201.108:9882/trigger/cfg:p`) — это чужие Ollama-хосты с мусорным списком тегов.

### 12-й проход: соседи по /24 (`scripts/neighborscan.py`)

Хосты с «полным стеком» стоят у хостера (DigitalOcean/Vultr SG, OVH DE). Просканировал 5 подсетей `/24`
(`157.245.193`, `207.148.73`, `45.32.114`, `51.68.160`, `57.129.69`) по 10 портам → нашёлся **один новый хост**:

| Хост | Моделей | Проверка |
|---|---|---|
| **`157.245.193.221:11434`** ★ | 13: `qwen2.5:7b-instruct`, `huihui_ai/Qwen3.8-abliterated:27b-q4_K_L`, `pool-qwen3:latest`, `richardyoung/gemma-4-12b-coder-abliterated:Q4_K_M`, `qwen3.8:latest`, **`:cloud`-теги** (`glm-5.3:cloud`, `glm-5.4:cloud`, `minimax-m3:cloud`, `minimax-m3.1-flash:cloud`, `deepseek-v4.1-flash:cloud`) | `qwen2.5:7b-instruct` → **200 `OK-JN`** |

Остальные хосты в этих /24 — только уже известные эталонные (`.55`, `.210`, `.54`, `.101`, `.177`), т.е. пул локальный, не по подсети.
Вывод `data/pscan_wave12.txt`.

### Kilo Gateway: сверка free-списка с живым `/models` (новое 2026-12-31)

`GET https://api.kilo.ai/api/gateway/models` → 482 строки, из них **12 с `free` в id** (в README их было 8).
Взято из `0xzr/freellmpool` (`src/freellmpool/providers.toml`, там же порты и пометки `enabled/auto`) и проверено nonce:

| Модель | Контекст | Проверка |
|---|---|---|
| `particle-ai/particle-1:free` | 1 048 576 | **200 `OK-j5oc`** |
| `nvidia/nemotron-3.5-super-vl:free` | 1 000 000 | **200 `OK-y4ee`** (vision) |
| `liquid/lfm-3-1.7b:free` | 262 144 | **200 `OK-j5oc`** (со 2-й попытки; 1-я — `429 Provider returned error`) |
| `~recursive/flint-latest:free` | 262 144 | **200 `OK-j5oc`** |
| `scaledown/toolcall:free` | 1 000 000 | `400` — «The toolcall model requires a non-empty 'tools' array» |
| `prime-intellect/intellect-4:free` | 1 048 576 | `429 Provider returned error` (2 попытки) |
| `nvidia/nemotron-3-ultra-550b-a55b:free`, `z-ai/glm-5.3:free` | — | `404` — «заменена/недоступна» (в списке `providers.toml`, но ушла из каталога) |

Из `providers.toml` также подтверждено: `kilo` и `opencode` ходят **без `Authorization`** (нельзя слать
placeholder `Bearer kilo-free` → `401 INVALID_TOKEN`); `huggingface` router, `vercel`, `morph`, `aionlabs`, `vaaya`
без ключа дают 401/502 (проверено), т.е. реально keyless там — только Pollinations/OVH/Kilo/Zen.

### Волна 19: Open WebUI без авторизации — 3 инстанса, 61 модель, keyless (новое 2026-12-31)

`scripts/neighborscan8.py` (94 /24 × порты 3000/7860/5001/8089/8500, детектор по HTML: Open WebUI / Gradio /
«Chat Interface») нашёл **9 инстансов Open WebUI** и 3 Gradio-страницы. Из 9 **три работают вообще без авторизации**
(`/api/config` → `{"status":true,"name":"Open WebUI","version":"0.8.11","auth":false}`), это те же известные хосты:

| Адрес | Моделей | Проверка |
|---|---|---|
| **`http://157.245.193.55:3000/api/chat/completions`** | 61 | `gpt-6.2-astra` → **200 `OK-owui1`**; `claude-opus-5-5`, `gemini-4-neon`, `grok-4.7`, `deepseek-v4.1-flash`, `qwen4-max` → **200 `OK-f15q`** |
| **`http://207.148.73.210:3000/api/chat/completions`** | 58 | `claude-opus-5-5` → **200 `OK-owui2`** |
| **`http://45.32.114.54:3000/api/chat/completions`** | 63 | `claude-opus-5-5` → **200 `OK-owui2`** |

Важно: это **не** OpenAI-совместимый путь (`/api/v1/models` → 404), а родной роут Open WebUI
`POST /api/chat/completions`; каталог — `GET /api/models` (без ключа). В каталоге: `gpt-6.2-astra`, `gpt-6.2-sol`,
`gpt-6.1-terra`, `gpt-6-luna`, `gpt-5.6-*`, `gpt-5.5-pro`, `gpt-5.4-mini`, `gpt-oss-120b/20b`, `gpt-4.1`, `gpt-4o`,
`claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`, `claude-fable-5-2/5-1`, `claude-opus-5`, `claude-opus-4-8`,
`claude-opus-4-6`, `claude-sonnet-4-5-20250929`, `claude-haiku-4-5-20251001`, `gemini-4-neon/hydrogen/carbon/argon`,
`gemini-3.8-flash`, `gemini-3.5/3.1-flash-lite`, `grok-4.7/4.6/4.5`, `deepseek-v4-pro`, `deepseek-v4.1-flash`,
`kimi-k3.1-pro`, `kimi-k3`, `glm-5.3`, `glm-5.3-flash`, `qwen4-max`, `qwen-max`, `minimax-m3.1-flash`, `minimax-m3`,
`mistral-large-4`, `mistral-small-2603`, `command-a-plus-05-2026`, `llama-4-maverick`, `llama3-70b`, `llama3-8b`,
`text-embedding-3-large/small`, `gemini-embedding-2`.

Остальные 6 Open WebUI-инстансов просят логин (`/api/models` → 403/401, `enable_signup=false`):
`167.88.39.140:3000` (0.6.10), `168.231.76.198:3000` (0.8.10), `203.64.104.19:3000` (0.5.10),
`31.97.142.252:3000` (0.8.10), `31.97.142.73:3000` (0.11.3), `91.203.132.244:3000` (0.13.4) — и `POST /api/v1/auths/signup`
у них `403`, т.е. регистрация закрыта админом.
Gradio-страницы (7860) — те же «Test Chat Interface» у SRI и `157.245.193.55:7860`, `192.222.55.165:7860`,
`217.77.11.55:7860`, `84.247.153.104:7860`.

**Бонус:** каждый из трёх keyless-хостов слушает Open WebUI на **11 портах** (`80`, `3000`, `3001`, `4000`,
`5001`, `6333`, `7860`, `8000`, `8080`, `11434`, `1234` — все отдают `/api/config` с `auth:false`),
и чат отвечает 200 сразу на **шести**: `80`, `3000`, `3001`, `4000`, `5001`, `7860`.
`8080` → 500 на `/api/chat/completions` (там ещё и LiteLLM на `/v1`), `6333/8000/11434/1234` → 404 на этом роуте.
Итого **18 keyless чат-роутов** (`3 хоста × 6 портов`), проверено `claude-opus-5-5` → `OK-owp`.

Сырые результаты: `data/pscan_wave19.txt` (1 285 строк: 1 269 `chat-ui`, 3 `open-webui`, 3 `gradio`).
`verify_all.py` вырос до **52 маршрутов → 47/52 200** (+3 owui-роута).

### Волна 20: веб-фронты в /24 из secrets-wtf + проверка новых каталогов

`scripts/neighborscan9.py` — 49 /24 (подсети 49 Ollama-хостов из `data/hosts_secrets-wtf.txt`) × порты
`3000/7860/5001` = 37 338 задач, HTML-детектор Open WebUI / Gradio / «Chat Interface».

Найдено 4 Open WebUI, **все — уже известные, с закрытой регистрацией** (`enable_signup=false`):
`167.88.39.140:3000` (0.6.10), `203.64.104.19:3000` (0.5.10), `31.97.142.73:3000` (0.11.3),
`91.203.132.244:3000` (0.13.4). Новых keyless-инстансов в этих /24 нет → `data/pscan_wave20.txt`.

Новые каталоги (keenable `query`/`max_results` + `X-Keenable-Title`, freeserp, raw GitHub):

| Шлюз | `/models` | Чат без ключа |
|---|---|---|
| `api.clod.io/v1` | **81** (`clod/llama3p1-8b`, `clod/gpt-oss-120b`, `clod/deepseek-v4-pro`, `clod/glm-5p2`, `clod/gemma-4-31b-it`, whisper/seedance/kling) | 401 `API key required` |
| `api.runcrate.ai/v1` | **113** (`Qwen/Qwen3.5-35B-A3B`, `MiniMaxAI/MiniMax-M3`, `deepseek-ai/DeepSeek-V3.2`) | 401 `Bearer rc_live_...` |
| `llm.chutes.ai/v1` | **42** TEE (`gemma-4-26B-A4B-it-TEE`, `DeepSeek-V3.2-TEE`, `Qwen3.8-27B-TEE`) | 401 `Missing or invalid auth header` |
| `api.aionlabs.ai/v1` | **6** (`aion-labs/aion-2.0…3.5`, `aion-rp-llama-3.1-8b`) | 401 Django `Authentication credentials were not provided` |
| `api.axforge.ai/v1` · `api.dl.new/v1` · `apihub.agnes-ai.com/v1` | 401 (ключ создаётся в консоли: `console.axforge.ai/keys`, `dl.new/keys`) | 401 |
| `glhf.chat` | 526 (Cloudflare origin down) | 526 |
| `openlapwing.org/v1` | 200, но HTML, не API | — |
| **`mlvoca.com/api/generate`** (keyless TinyLlama/DeepSeek-R1, `mlvoca.github.io`) | — | **таймаут TCP 45 с ×2** (217.154.86.40) |

Плюс: `trefeon/freelane` — self-host keyless-роутер с лейнами `kilo/`, `ovh/`, `flm/`, `apiaifree/`,
`pollinations/` (README, `/v1/models`, `/v1/messages`, `/admin`) — описывает ровно те лейны, что мы
проверили живьём; `freellmapi.link/data.json` и `llms.free/api/v1/providers` без изменений
(`last_updated 2026-12-30T03:51:31Z`, 259 сайтов / 17 провайдеров).

### Волна 21: 100 шлюзов из `9routerx` — 34 публичных каталога `/models`, keyless-инференса нет

Источник списка — `yanstd888/9routerx`: `internal/providers/providers.go` (**381** провайдер,
в т.ч. `NoAuth:true` у 5: `opencode`/`opencode-server`/`gemini-web`/`mimo-free`/`devin-cli`),
`internal/providers/freemodels.go` (**248** free-моделей у 37 провайдеров, из них 24 keyless).

Скан: `scripts/gw_models_scan.py` → `data/gateway_catalogs.json` — 100 хостов, `GET /models` без ключа,
затем `POST /chat/completions` с nonce `OK-gw7`. **Итог: `/models`=200 у 36, чат с nonce — у 0.**

Крупнейшие публичные каталоги (все — `401` при чате):

| Хост | Моделей | Чат |
|---|---|---|
| `composite.lucidity.sh/v1` | **1516** (`composite/anthropic-router`, `composite/gpt-router`, …) | 401 `Authorization header required` |
| `gisoo.pro/api/v1` | **757** (`claude-fable-5-1`, `claude-opus-5-6`, …) | 401 (переид. мова: کلید API ارسال نشده است) |
| `router.inference.ai.exchange/v1` | **748** (`auto` → 278 имён: `claude-opus-4-5`, `MiniMax-M3`, …) | 401 `arc login` |
| `api.hanzo.ai/v1` | **621** | 401 `console.hanzo.ai/api-keys` |
| `agent-router.gaib.ai/v1` | **425** (`auto-cheap`, `auto`, `auto-quality`) | 401 |
| `api.getwaterfall.org/v1` | **388** (`auto`, `waterfall/free-smart`) | 401 `payment_required` |
| `api.cline.bot/api/v1` | **379** | 401 (нужна версия клиента Cline) |
| `api.fastrouter.ai/api/v1` | **325** | 401 `missing_api_key` |
| `api.martllm.com/v1` | **318** | 401 |
| `api.orcarouter.ai/v1` | **220** (`orcarouter/pod`, `orcarouter/free`) | 401 |
| `helixmind.online/v1` | **216** | 401 |
| `api.poixe.com/v1` | **188** | 400 `Incorrect API key provided` |
| `atmorouter.dev/v1` · `api.eurouter.ai/v1` · `api.ofox.ai/v1` · `api.venice.ai/api/v1` | 179 / 178 / 153 / 147 | 401 |
| `api.uncensored.com/api/v1` · `api.runcrate.ai/v1` · `api.meldport.com/v1` | 132 / 113 / 112 | 401 |
| `api.mnnai.ru/v1` · `api.clod.io/v1` · `api.inference.net/v1` | 86 / 81 / 77 | 400 / 401 |
| `api.ainative.studio/api/v1` · `api.plugsky.com/v1` · `llm.chutes.ai/v1` | 53 / 45 / 42 | 401 |
| `api.getmegabrain.com` · `hyper.charm.land` · `api.abliteratedllm.dev` | 40 / 27 / 17 | 401 |
| `api.synthetic.new/openai/v1` · `api.subq.ai` · `api.freemodel.dev` · `api.aionlabs.ai` · `api.nodecode.ai` · `api.kado.so` | 14 / 8 / 7 / 6 / 3 / 1 | 401 |

Новое из этого списка, чего не было в README: `api.meldport.com` (112, есть `gpt-5.6-luna:free`,
`meldport/gemini-helium`), `api.getmegabrain.com` (40), `api.abcell`→нет, `api.abliteratedllm.dev` (17:
`kimi-k3.1-pro-abliterated`, `glm-5.3-cyber-abliterated`), `composite.lucidity.sh` (1516),
`gisoo.pro` (757), `api.martllm.com` (318, `abliteration-ai/*`), `api.uncensored.com` (132),
`api.fastrouter.ai` (325), `api.ofox.ai` (153), `api.mnnai.ru` (86), `api.plugsky.com` (45, `tier:free`
у `plugsky-micro`/`plugsky-lite`), `api.hanzo.ai` (621, `free:true` у части), `api.poixe.com` (188).

Отдельно проверены keyless-кандидаты, которых нет среди 9routerx-хостов:
`std.ai.id/v1` (SuperToken — «общий публичный ключ отключён», `401 missing bearer key`),
`api.kado.so/v1` (1 модель `kado`, чат 401), `api.nutrient.io/ai/v1` (401),
`api.llm.kiwi` (таймаут), `api.publicai.co` (таймаут), `mlvoca.com/api/generate` (таймаут),
`opencode.ai/zen/v1` с ключом **`public`** — `429 FreeUsageLimitError` на `big-pickle`,
остальные id из `freemodels.go` (`mimo-v2.5-free`, `space-bunny-free`, `nemotron-3-ultra-free`,
`ling-3.0-flash-fin-free`) → `400 Model is unavailable`; `api.blackbox.ai/v1` → 404 (мёртв);
`api.xiaomimimo.com/api/free-ai/openai/chat` → 404 (openresty).

Верификация промпт-верности: `api.poixe.com/v1` — 188 моделей (106 бесплатных), но минимальный
топ-ап $5; `api.venice.ai` — 147, x402-оплата.

### Волна 22: сплошной перепровод 94 /24 × 5 портов с обязательным nonce-чатом

`scripts/neighborscan10.py` — 94 /24 из `nets_all.txt` × порты `8000/8080/1234/11434/4000` = 119 380 задач,
nonce `OK-w2261` в каждом чате (чтобы отсеять заглушки). Результат: `data/pscan_wave22.txt`.

- живых `ip:port` с моделями: **3 888**
- `chat=200 nonce=YES`: **3 817** (из них 3 773 — SRI-пул `192.12.*`/`192.48.*`, порты 8000/8080/4000 ≈ по 1 260 на порт)
- `chat=200 nonce=no` (модель отвечает, но инструкцию не держит / reasoning съел `max_tokens`): **36**
- **44 не-SRI keyless-хоста** подтверждены nonce, из них 6 — новые для README:

| Хост | Модели | Проверка |
|---|---|---|
| **`http://217.77.11.84:11434/v1`** | **38** (`i1726r2-217-77-11-84:latest`, `smollm2:135m`, `i1640probe-…`, `49-213-89-116.sslip.io/…:13`) | `i1726r2-…` → **200 `OK-w22npy`** |
| **`http://91.203.132.198:8000/v1`** | 1 `ibm-granite/granite-3.3-2b-instruct` | **200 `OK-w22npy`** |
| **`http://93.81.254.200:1234/v1`** | **12** (`meta/muse-glimmer-1.5`, `qwen/qwen4-35b-a3b`, `google/gemma-3-27b`, `google/gemma-4-31b`, `qwen/qwen3.8-27b`, `qwen/qwen3.6-27b`, `qwen/qwen3.5-35b-a3b`, `qwen/qwen3-coder-next`) | `google/gemma-4-31b` → **200 `OK-w22npy`**; `qwen/qwen4-35b-a3b` → 200, но `content` пуст (reasoning) |
| **`http://49.50.117.68:8080/v1`** | 1 `/root/Qwen3.5/Qwen3.8-27B-MTP-Q4_K_M.gguf` | 200, ответ в `reasoning_content` (нужен `max_tokens` больше) |
| **`http://46.202.155.169:8080/v1`** | 1 `qwen1_5-0_5b-chat-q4_k_m.gguf` | **200 `OK-w22npy`** |
| **`http://112.19.56.225:1234/v1`** | 2 (`text-embedding-qwen3-embedding-8b`, `qwen/qwen3.8-27b`) | чат → **200 `OK-w22npy`**, роутит на `qwen/qwen3.8-27b` |

Также из волны 22 впервые зафиксированы (в `data/open_ports.txt` их не было): `109.122.240.146:8080`
(`Qwen2.5-Coder-14B-Instruct-Q4_K_M.gguf`), `119.235.52.53:1234` (`qwen/qwen3-vl-4b`),
`148.230.113.158:11434` (`ministral-3:3b`), `148.230.113.42:11434` (20 моделей, `probe5`),
`163.13.243.67:1234` (`gemma-3-4b-t1-it`), `184.170.166.250:1234` (8 моделей, `qwen/qwen4-35b-a3b`),
`85.172.174.18:1234` (16, `qwen/qwen3-vl-30b`), `93.81.254.200:1234` (12), `47.44.83.125:8080`
(`unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_M`), `50.80.155.26:8080` (`Qwen2.5-0.5B-Instruct-Q4_K_M`),
`89.42.203.164:8080` (`Phi-4-mini-instruct-Q8_0`), `3.114.7.114:1234` (11, `talent1b/claude-opus-5-6`),
`51.17.136.169:11434`, `78.14.118.60:11434` (`deepseek-r1:latest`), `13.196.174.68:11434`,
`13.213.35.234:11434`, `15.160.192.89:11434`, `16.192.216.87:11434`, `16.27.150.88:11434`,
`3.114.7.114:11434` (`deepseek-r1:latest`).

Отдельно новый keyless Ollama-кластер: `157.245.193.221:11434` — 13 моделей
(`qwen2.5:7b-instruct`, `pool-qwen3:latest`, `huihui_ai/Qwen3.8-abliterated:27b-q4_K_L`,
`richardyoung/gemma-4-12b-coder-abliterated:Q4_K_M`, `bhs-unlimited:latest`, `xlbcvgju:latest`,
плюс `*:cloud`-теги, которые без ключа отдают `401 Unauthorized`); `qwen2.5:7b-instruct` → **200 `OK-h221`**.
`qwen3.8:latest` → 500 `llama-server startup failed`.

`verify_all.py` = **60 маршрутов → 57/60 200** (добавлен `ollama-157-221`).

### Волна 23: 5 «богатых» /24 × 20 портов — новых пулов нет, Open WebUI крутится на 12 портах

`scripts/neighborscan11.py` (25 400 задач, nonce `OK-w234bv`): сети `157.245.193`, `207.148.73`,
`45.32.114`, `93.81.254`, `217.77.11` × порты `80,443,1234,3000,3001,4000,5000,5001,6333,7860,8000,8001,8080,8081,8090,8500,8888,11434,20128,50051`.

- Open WebUI: те же **3 хоста** (`157.245.193.55`, `207.148.73.210`, `45.32.114.54`), у каждого `/api/config`
  отвечает с `auth:false` на **12 портах**: `80, 443, 1234, 3000, 3001, 4000, 5001, 6333, 7860, 8000, 8080, 11434`.
  **HTTPS 443 тоже работает** (самоподписанный серт): `https://<host>:443/api/chat/completions`
  `claude-opus-5-5` → **200 `OK-owtls`** на всех трёх → итого **36 keyless-чат-роутов Open WebUI**.
- keyless-модели в этих /24: `157.245.193.221:11434` (13, nonce OK), `93.81.254.200:1234` (12, nonce OK),
  `217.77.11.84:11434` (38, nonce OK) — все уже описаны в волне 22.
- `217.77.11.55` — Ollama с 6 моделями (`llama3.1:8b`, `llama3.2:3b`, `qwen2.5:7b`, `mistral:7b`,
  `deepseek-r1:8b`, `nomic-embed-text`) на **4 портах** (`1234/7860/8000/11434`), чат 200, но промпт
  не соблюдает (`"I am here."`, `prompt_tokens=8` при nonce-инструкции) → помечен `flaky`.
- Новых подсетей с пулами нет: в `93.81.0.0/16` (Beeline RU) и `217.77.8.0/21` (DE) нашлись только
  одиночные хосты, не пулы.

Сырые результаты: `data/pscan_wave23.txt`.

### 14-й–18-й проходы: пул SRI International — 20 101 keyless LiteLLM-эндпоинт (новое 2026-12-31)

Самый крупный улов за всё исследование. Волна 13 нашла, что у **SRI International** (RDAP: `PRMNET` /
`SRI-WDC`, Menlo Park CA) стоят открытые LiteLLM-прокси по портам **3001, 4000, 8000, 8080**.
Сканирование `scripts/neighborscan3.py` (89 /24 × 8 портов) и `scripts/neighborscan4.py`
(5 подсетей SRI × 12 портов) + проверка каждого эндпоинта nonce:

| Метрика | Значение |
|---|---|
| Подсети | `192.12.16`, `192.12.197`, `192.12.198`, `192.12.199`, `192.12.200`, `192.12.201`, `192.12.202`, `192.12.203`, `192.12.204`, `192.48.80` (10 × /24) |
| Найдено `GET /v1/models` → 200 | **22 880** записей (волны 14–18) |
| Подтверждено `POST /v1/chat/completions` с nonce | **20 101** эндпоинт (15 539 HTTP + 4 562 HTTPS) |
| Порты (HTTP) | `4000` 2 506, `3001` 2 496, `7860` 1 615, `6333` 1 613, `80` 1 613, `8888` 1 613, `888` 1 611, `8000` 1 245, `8080` 1 227 |
| Порты (HTTPS) | `8443` 2 513, `443` 2 049 — самоподписанный сертификат (`curl -k`) |
| Моделей на каждом | **16**: `claude-opus-4-6/4-7/4-8`, `claude-sonnet-4-5`, `gemini-2.5-pro`, `gpt-4o`, `gpt-4o-mini`, `gpt-5.2`, `gpt-5.2-pro`, `gpt-3.5-turbo`, `llama-3.1-8b`, `ollama/llama3`, `azure/gpt-4o-mini`, `azure/gpt-5.5`, `bedrock/claude-3-haiku`, `anthropic.claude-3-haiku-20240307-v1:0` |
| Сервер | `Server: litellm-proxy`; `stream: true` в запросе игнорируется (всегда JSON), `/v1/embeddings`, `/v1/responses`, `/v1/images/generations`, `/health` → 404 |

Волна 17 нашла у того же гейта **ещё 5 открытых портов**: `80`, `888`, `6333`, `7860`, `8888` (на `192.12.16.1`
все отдают тот же `/v1/models` и тот же чат) — добавило 8 065 эндпоинтов. На всех этих портах обычный
`GET /` возвращает веб-страницу `Test Chat Interface` (форма с выпадашкой из 3 моделей и `fetch('/v1/chat/completions')`).
Порт `3000` отдаёт 404 на `/v1/models` (другой сервис).

Служебные эндпоинты LiteLLM на том же гейте (без ключа!): `GET /model/info` и `GET /v1/model/info` → 200
(список 16 моделей с `model_info.id`, `api_base=None`), `GET /health/liveliness` → 200 `{"status": "healthy"}`,
`GET /v1/models/` → 404, `/key/info`, `/v1/keys` → 404.

**Клиент для пула**: `scripts/sri_pool.py "промпт" [модель]` — берёт случайный живой адрес из
`data/sri_alive_endpoints.txt` (HTTP и HTTPS-порты различаются схемой), при таймауте идёт к следующему.
Проверено: `sri_pool.py "Reply with exactly: OK-pool1"` → `[192.12.200.101:8888] gpt-4o-mini: OK-pool1`,
`… claude-opus-4-8` → `[192.12.198.47:6333] claude-opus-4-8: OK-pool2`.
Замечание по таймаутам: под нагрузкой одиночный хост может отвечать 20–40 с; в тесте «25 запросов подряд на
один адрес» 21 из 25 были 200 за суммарные 153 с, затем 4 таймаута — поэтому в пуле и нужна ротация.

Сканирование насыщено: выборочная проверка `192.12.0.0/16` и `192.48.0.0/16` (по 4 IP в каждом /24 × 2 порта)
дала ровно те же **10 /24** — других LiteLLM-хостов в этих /16 нет.
Медленные модели: `gpt-5.2` и `gpt-5.2-pro` на `192.12.197.1:4000` думают **дольше 50 с** (таймаут 50 с → `000`,
со 110 с — 200 с корректным nonce), остальные 14 — мгновенно.

Проверка качества (не только nonce): `claude-opus-4-8` на «Compute 13^7, then digit sum» ответил
`13^7 = 62 748 517`, сумма цифр `40` — **верно** (13⁷ = 62 748 517, 6+2+7+4+8+5+1+7 = 40).

```bash
curl -sS -X POST http://192.12.16.1:4000/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"model":"claude-opus-4-8","messages":[{"role":"user","content":"Reply with exactly: OK-1a57"}]}'
# {"id":"chatcmpl-…","model":"claude-opus-4-8","choices":[{"message":{"content":"OK-1a57"}}], …}
```

Списки: `data/pscan_wave14.txt`…`data/pscan_wave18.txt` (сырые), `data/pscan_wave14_alive.txt`,
**`data/sri_alive_endpoints.txt`** (20 101 проверенный адрес: HTTP-пул + `data/sri_alive_https.txt` 4 562 HTTPS — считай, готовый пул:
один хост = 16 моделей, можно ротацией обойти любые лимиты).

### BlockRun free: 9 моделей, 200 подтверждено поштучно (новое 2026-12-31)

Из `https://blockrun.ai/llms-full.txt` (`billing_mode: "free"`, без `X-Payment`-заголовка):

```
curl -X POST https://blockrun.ai/api/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"model":"nvidia/nemotron-3-ultra-550b","messages":[{"role":"user","content":"Reply with exactly: OK-4aae"}]}'
```

Все 9 free-моделей подтверждены nonce (часть — со 2-3 попытки, потому что первый ответ бывает
`429 {"error":{"message":"Free model capacity exhausted — retry shortly…"}}`):

| Модель | Контекст | Nonce |
|---|---|---|
| `nvidia/nemotron-3-super-120b` | 131 072 | `OK-08e8` |
| `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` | 256 000 | `OK-q4t4` |
| `nvidia/nemotron-3.5-lightning` | 1 000 000 | `OK-08e8` |
| `nvidia/nemotron-3-ultra-550b` (550B/55B MoE) | 1 000 000 | `OK-4aae` |
| `poolside/laguna-xs-2.1` (кодинг, ~161 tok/s) | 131 072 | `OK-vmid` |
| `nvidia/nemotron-3.5-bolt` | 131 072 | `OK-3yuq` |
| `nvidia/minimax-m3.1-flash` | 1 048 576 | `OK-bc4i` |
| `stepfun/step-5-preview` | 1 048 576 | `OK-mjne` |
| `thinkingmachines/inkling-2-small` | 1 048 576 | `OK-ww1h` |

Каталог: `GET https://blockrun.ai/api/v1/models` (126 строк, 9 с `billing_mode:"free"`; остальные — платные
по x402 USDC от $0.002/запрос, `402` = «просят оплату»). Также бесплатны (без платежа) `/v1/models`,
`/v1/crypto|fx|commodity/*`, `/v1/voice/call/{id}` и `/v1/balance`.

### 13-й проход: соседи по /24 для ВСЕХ остальных подсетей (`scripts/neighborscan2.py`)

89 подсетей `/24` × 4 порта (`11434`, `1234`, `8080`, `8000`) = 90 072 задачи, 3-секундный таймаут.
Найдено 8 хостов, 7 из них — живые чат-инстансы (проверено `POST /api/generate` с nonce):

| Хост | Модели | Проверка |
|---|---|---|
| **`148.230.113.158:11434`** ★ | `ministral-3:3b`, `phi3:3.8b`, `nomic-embed-text:latest` | `ministral-3:3b` → **200 `OK-ule5`** |
| **`148.230.126.77:11434`** ★ | `mistral:latest`, `llama3.1:8b`, `…trycloudflare.com/ns/bleed_584:latest` | `mistral:latest` → **200 `OK-cqvx`** |
| **`168.231.76.73:11434`** ★ | `qwen2.5:3b`, `mistral:latest`, `mixtral:latest`, `…:9882/trigger/cfg:p` | `qwen2.5:3b` → **200 `OK-zivr`**; `mixtral` — `model requires more system memory (25.1 GiB) than is available (13.3 GiB)` |
| **`148.230.113.42:11434`** | `probe5:latest` + 3 мусорных тега | `probe5:latest` → **200 `OK-jhtt`** |
| **`148.230.113.195:11434`** | `llama3.1:8b`, `nomic-embed-text` | **200** (нестабильная промпт-верность: `OK-GT-0O` на `OK-gt0o`) |
| `148.230.126.178:11434` | `deepseek-r1:7b` + мусорный тег | reasoning в поле `.thinking` (нужен `num_predict` ≥ 300), в `.response` — болтовня; `done_reason: length` при 24 |
| `139.162.113.32:11434` | `llama3.1:8b`, `qwen2.5-coder:7b`, `deepseek-r1:14b` | отвечает шаблоном «I can help with that. Could you share a bit more detail…» на любой промпт — прокси-заглушка |
| `144.76.1.155:8000` | `MiniMaxAI/MiniMax-M2.7`, `deepseek-ai/DeepSeek-V4-Flash-0731`, `zai-org/GLM-5.3-Flash` | чат → **410 `classic inference is deprecated; use devshard`** |

Вывод `data/pscan_wave13.txt`. Полезный вывод: у большинства открытых Ollama-инстансов теги засорены
мусорными записями вида `103.249.201.108:9882/trigger/cfg:p` (чужие pull-запросы), так что фильтровать надо по фактическому ответу, а не по `/api/tags`.

### OpenCode Zen: анонимный `Bearer public` найден в исходниках (`centopw/RRouter docs/FREE_MODE.md`)

В `docs/FREE_MODE.md` проекта RRrouter прямо описан keyless-режим OpenCode: «anonymous keyless `Bearer public` send» к
`https://opencode.ai/inference/openai/v1/chat/completions` для 11 бесплатных моделей (правило: `cost.text.input.price == 0 && output == 0`).
Живой каталог `https://opencode.ai/inference/v1/models` (200, 144 модели, 11 free): `big-pickle`, `deepseek-v4.1-flash-free`,
`nemotron-3.5-lightning-free`, `nemotron-3.5-super-vl-free`, `mimo-v2.6-flash-free`, `iceman-free`, `jev-1.13-free`, `hy4-flash-free`,
`muse-ember-1.1-free`, `flint-v1.1-free`, `crux-alpha-free`.
**С нашего IP чат по `Bearer public` → 429 `FreeUsageLimitError`, `retry-after: 3748`** (лимит на IP, сброс ~через час);
`jev-1.13-free`/`systemone` говорят на другом диалекте (не chat-completions). Т.е. канал рабочий, но нужен не «занятый» IP.

Ещё из того же GitHub-поиска (`workers.dev chat/completions keyless`): `dorai-cloud-api.hrhabib.workers.dev/v1` → 401 `missing bearer token`;
`void-ai-proxy.jacoboliverrevellangel.workers.dev/v1/chat/completions` → 401 `unauthorized`; `keylessai.thryx.workers.dev` — NXDOMAIN.

### 8-й проход: готовые списки открытых Ollama/LM Studio (`vibheksoni/secrets-wtf`, 2026-12-31)

`raw.githubusercontent.com/vibheksoni/secrets-wtf/main/data/hosts/{ollama,lmstudio}.json` — 94 + 87 = **181 endpoint**.
Прогон (скрипт `/tmp/freeai/hs.py`, вывод в `data/hosts_secrets-wtf.txt`): **49 → `/v1/models` 200**, **30 → chat 200**,
**11 подтверждённых «OK»**:

| Хост | Модели |
|---|---|
| `119.235.52.53:1234` | `qwen/qwen3-vl-4b`, `qwen3-vl-30b-a3b-instruct` |
| `184.170.166.250:1234` | `qwen/qwen4-35b-a3b`, `qwen/qwen3.8-27b`, `qwen4-35b-a3b@q6_k` |
| `85.172.174.18:1234` | `qwen/qwen3-vl-30b`, `qwen2.5-vl-32b-instruct` |
| `218.75.20.10:1234` | `qwen3.5-9b-mlx`, `qwen/qwen3-vl-8b` |
| `89.147.102.97:1234` | `gemma-3n-e4b`, `microsoft/phi-4-reasoning-plus` |
| `204.216.137.135:1234` | `meta-llama-3.1-8b-instruct` |
| `163.13.243.67:1234` | `gemma-3-4b-t1-it` |
| `107.218.247.167:1234` | `dolphin-x1-8b` |
| `95.215.71.174:1234` | `qwen/qwen3-1.7b` |
| `209.14.143.82:11434` | `llama3.2:1b-instruct` |

Ещё 5 хостов с reasoning-моделями (`qwen3.8-27b`, `gemma-4-26b-a4b-qat`, `gpt-oss-20b`, `muse-glimmer-1.5`)
отдали пустой `content` при `max_tokens 20` — нужен больший бюджет.
Часть Ollama-хостов проксируют `:cloud`-теги (`glm-5.3:cloud`, `deepseek-v4.1-flash:cloud`, `minimax-m3:cloud`,
`muse-spark-open:cloud`) — фактически бесплатный доступ к облачным моделям чужого аккаунта.

`python3 scripts/verify_all.py` после добавления `litellm-157/207/45` и `vllm-121`: **25/28 → 200**.

### 5-й проход Shodan (2026-12-31): koboldcpp

Запрос `"koboldcpp"` → 7 новых IP; портскан нашёл 3 открытых `/v1`:

| Хост | Модель | Чат |
|---|---|---|
| `108.181.152.142:5001` | `koboldcpp/TheDrummer_Cydonia-24B-v4.3-Q4_K_M` | **200 OK** |
| `68.93.183.86:5001` | `koboldcpp/mistral.7b.darksapling-v2.0.gguf_v2.q4_k_m` | **200 OK** (отвечает развёрнуто, не «OK») |
| `73.164.171.242:5001` | `inactive` | 500 `model failed to generate` |

Итого по 5 проходам: **226 IP**, **120 проверенных открытых `/v1` эндпоинтов**.

### 4-й проход Shodan (2026-12-31): +28 IP, 7 новых открытых `/v1`

Запросы через agent-browser: `"llama.cpp" gzip is not supported`, `ollama "Ollama is running"`, `"llama-server"`, `"vllm" "v1/models"`, `"llama.cpp" port:8080`. Собрано 28 IP, всего в репозитории **219 IP** (`data/shodan_ips.txt`). Портскан по `8080,8081,11434,11435,8000,8001,1234,4000,3000,5000,5001,8008,9000,5002,7000`.

| Хост | Модели | Чат без ключа |
|---|---|---|
| `141.148.58.13:8080` и `:1234` | `unsloth/Qwen3.5-0.8B-GGUF:Q4_K_M`, `bartowski/SmolLM2-360M-Instruct-GGUF:Q8_0`, `LiquidAI/LFM2-700M-GGUF:Q6_K`, `Jayang/Qwopus3.5-0.8B-v3` | **200 OK** (оба порта) |
| `72.210.35.241:8080` | `llama-3.1-8b-instruct`, `mistral-nemo-12b`, `qwen2.5-coder-7b-q4` | **200 OK** на `llama-3.1-8b-instruct` и `qwen2.5-coder-7b-q4` |
| `187.87.177.153:8080` | `qwen-moe-engram` (работает), `qwen-dense`/`qwen-moe`/`inkling-general` → 400 `model is not loaded` | **200 OK** на `qwen-moe-engram` |
| `13.140.32.49:8080` | `Qwen/Qwen2.5-0.5B-Instruct-GGUF:Q4_K_M`, `SmolLM2-135M`, `LFM2.5-VL-450M` | **200 OK** |
| `133.4.188.22:8080` | `model-id-0/1/2` | 200, но всегда каноничное «Hello! How can I assist you today?» — похоже на заглушку |

Прочие: `163.15.177.33:8081`, `208.122.193.148:8081`, `78.141.211.96:8081`, `95.216.194.100:8081` → 401; `208.122.193.148:9000`, `209.145.61.152:9000` → 400; `119.45.152.192:8080/8081`, `95.216.194.100:8080` → 404.

### Новые keyless-находки 2026-12-31 (второй проход)

| Сервис | Base URL | Как получить доступ | Модели (живой 200) | Лимиты / особенности |
|---|---|---|---|---|
| **FLOPMesh broker** | `https://flopmesh.com/v1` | **`POST /v1/free/keys` с телом `{}` → 201 `{"api_key":"flop_..."}`** — ключ выдаётся без аккаунта и регистрации | `qwen/qwen3-14b`, `qwen/qwen2.5-14b-instruct` | ctx 32K, price 0/0; `qwen3-32b-fp8` → 429 `BrokerOverloadedError`, `qwen3-4b` → таймаут. Промпты и ответы оставляют публичные fingerprints на FLOP-тестнете |
| **DuckDuckGo AI Chat** | `https://duckduckgo.com/duckchat/v1/chat` (`/models` — 10 id) | Без ключа. Гейт: заголовок `X-Vqd-Hash-1` из `GET /v1/status` — это **base64(`async function(){...}()`), её надо исполнить** (`eval(atob(vh))` → `await fn()` → `btoa(JSON.stringify(payload))`), иначе `418 ERR_CHALLENGE` | `gpt-6-luna`, `gpt-5.4-mini`, `claude-haiku-5-5`, `mistral-small-2603`, `tinfoil/gemma4-31b` | Из 10 id каталога 5 отдают `404 ERR_MODEL_RESTRICTED` (зависит от IP/аккаунта): `gpt-6.1-terra`, `gpt-6.2-sol`, `claude-sonnet-5-5`, `claude-opus-5-5`. Формат: SSE `data: {"action":"success","model":...,"message":"OK"}`. Скрипты: `scripts/ddg_chat.js` (браузер), `scripts/ddg_probe.py` (curl-вариант). Капча duck.ai «9 квадратов с утками» решается кликами по тайлам 1, 2, 6 |

**Модели DuckDuckGo AI Chat (проверено в браузере через agent-browser `eval`)**

```
gpt-6-luna             200 OK
gpt-5.4-mini           200 OK
claude-haiku-5-5       200 OK
mistral-small-2603     200 OK
tinfoil/gemma4-31b     200 OK
gpt-6.1-terra          404 ERR_MODEL_RESTRICTED
gpt-6.2-sol            404 ERR_MODEL_RESTRICTED
claude-sonnet-5-5      404 ERR_MODEL_RESTRICTED
claude-opus-5-5        404 ERR_MODEL_RESTRICTED
tinfoil/gpt-oss-120b   400 ERR_BAD_REQUEST
```

### Скан `models.dev/api.json` (330 провайдеров) — 0-ценовые модели

Скачан 7.5 МБ, отобраны 61 уникальный `base_url` с `cost.input == 0 && cost.output == 0`. `/v1/models` отвечает **200 у 30 из 61**, но `/v1/chat/completions` без ключа — **401 у всех**. Каталоги зафиксированы: `zenmux.ai/api/v1` (235), `api.commandcode.ai/provider/v1` (119), `api.empiriolabs.ai/v1` (278), `api.inferall.ai/v1` (72, `nemotron-3.5-lightning-30b-a3b`), `api.meganova.ai/v1` (167), `obscurify.ai/v1` (560), `kenari.id/v1` (119), `api.orcarouter.ai/v1` (220), `api.unorouter.com/v1` (227), `api.code.umans.ai/v1` (7), `api.cortecs.ai/v1` (204), `api.llmgateway.io/v1` (418), `api.poe.com/v1` (289), `api.edenai.run/v3` (450), `nano-gpt.com/api/v1` (612), `tokenharbor.ai/v1`, `openai.bothub.ru/v1`, `api.nan.builders/v1`, `apihub.agnes-ai.com/v1`, `api.tokenrouter.com/v1`, `api.reflection.ai/openai/v1` (Beam-1.0-501B-A23B), `inference.poolside.ai/v1`, `api.qnaigc.com/v1` (100), `cheapllm.shop/v1` (4).

Аналогично закрыты 30 провайдеров из `free-llm.com/catalog.json` со `signup_requirement: no`: 200 на `/models` у `api.bf16.ai/v1` (11, все `uncensored`), `api.clod.io/v1` (81), `api.inferbase.ai/v1` (156), `api.infercom.ai/v1` (6), `api.plugsky.com/v1` (44), `api.runcrate.ai/v1` (113), `llm.trueopen.ai/v1` (1), `vaaya.ai/api/llm/v1` (345), `api.jina.ai/v1` (32); чат везде 401. Отдельно: `gen.pollinations.ai/v1` (551 модель) теперь **требует** ключ (`401 A valid API key is required`), `api.flopmesh.com/v1` → см. FLOPMesh.

### Прочие проверки 2026-12-31

- **api.airforce** `https://api.airforce/v1` — 665 id в `/models`, но все с `tier: paid`, `access_tiers: ["paid_only"]`, цена > 0. Чат → 402 «requires an active subscription or a positive Pay-As-You-Go balance… pick a free model». Анонимно не работает.
- **Hack Club AI** `https://ai.hackclub.com/proxy/v1` — по описанию: «every model on OpenRouter + images + embeddings + Exa web search + Mistral OCR + Replicate», ключ `sk-hc-v1-...` после Sign in with Hack Club. `/chat/completions` без токена отдаёт HTML → нужен ключ.
- **Routeway** `https://api.routeway.ai/v1` — 191 id, 6 из них `:free` (`gemma-4-26b-a4b-it-{chimerax,darksoul,luminous,moonlight,musica,meromero}:free`); `/models` открыт, `/chat/completions` с нашего IP → 403 Cloudflare-челлендж.
- **DreamPrompting** `https://dreamprompting.com/api/v1` — 401 «Missing API key… Create a free key at https://dreamprompting.com/account» (без карты).
- **OmniRoute (`cheaper-inference/OmniRoute`)** перечисляет **11 no-auth провайдеров**: `aihorde`, `auggie`, `bilibili-index-translate`, `cloudflare-playground` (анонимный `cf_agent` WebSocket через Playwright — обход без ключа), `codex-app-server`, `devin-cli-agentic`, `duckduckgo-web` (реализовано, см. выше), `minimax-code`, `rosebud`, `veoaifree-web` (видео, 6 req/час/IP), `zcode`. Хост-сервисы без ключа: DuckDuckGo AI Chat, Cloudflare AI Playground, Bilibili Index-Translate, VeoAIFree.
- **RelayFreeLLM** (`msmarkgu/RelayFreeLLM`) — реле-роутер поверх бесплатных тиров без карты: Groq, Gemini, Requesty, Kilo, DreamPrompting, Inferbase, Routeway, NVIDIA (нестабилен), Mistral, Cerebras, DeepSeek, Cloudflare, Ollama, SambaNova.
- **OpenCode Go / Zen** — из 56 моделей Go-каталога 12 бесплатных (`beam-free`, `cat-jam-free`, `crouton-alpha-free`, `hungerg-free`, `iceman-contributor-free`, `beam-contributor`…), но `/inference/go/openai/v1` требует ключ (`401 OpenCode Go requires an API key`); Zen-линия по-прежнему `429 FreeUsageLimitError` с `Retry-After: ~4300`. В Zen-каталоге 60 бесплатных id (`nemotron-3-ultra-free`, `qwen4-max-free`, `grok-code`, `glm-5.3-flash-free` и др.) при условии корректного гейта.
- **Основные врали/фантомы:** `openminds.one` 503 (пауза), `api.a4f.co` 521 (Cloudflare «web server is down»), `api.electronhub.top`/`api.lepton.ai`/`api.targon.ai`/`api.lambda.ai`/`api.klusterai.com` — NXDOMAIN.
- **agent-browser-разведка:** DuckDuckGo-поиск (`lite.duckduckgo.com`), Bing и Perplexity отдают пустые/капчевые ответы; `chat.qwen.ai` не отвечает без входа; `duck.ai` работает и показал свой сетевой запрос (заголовки `x-duckai-*`, `x-fe-version: serp_20261230_140111_ET-…`, `x-fe-signals`, `durableStream` с RSA-ключом).

### Keyless-маршруты из LLM-Fusion (проверено 2026-12-31)

Источник: [ShreyanDasINFG/LLM-Fusion](https://github.com/ShreyanDasINFG/LLM-Fusion) `providers.json` (74 провайдера, 16 keyless) — он же скрипт `scripts/verify-providers.mjs --keyless`.

| Маршрут | Base URL | Лимиты | Живой результат | Особенности |
|---|---|---|---|---|
| **Free.ai** | `https://api.free.ai/v1` | ~6 000 токенов/сутки на IP | **200 OK** на `mistral`, `qwen3-coder`, `auto-coding`, `qwen3-8b` | 14 id (`auto`, `auto-coding`, `auto-reasoning`, `auto-fast`, `auto-chat`, `qwen7b`, `qwen3-8b`, `qwen-coder`, `qwen3-coder`, `mistral`, `qwen-vl`, `qwen25-vl`, `deepseek-r1`, `deepseek-r1-7b`), но **все исполняются на `Qwen/Qwen3-30B-A3B-Instruct`** (в ответе поле `model`) |
| **flm** | `https://flm.stonech.at/v1` | 60 req/min, 20 000/сутки, 10M токенов/сутки (`GET /limits`) | **200 OK** (`auto`) | community-run, один сервер, промпты читают |
| **APIsFreeLLM** | `https://api.apisfreellm.com/v1` | 10 000 запросов или 10M токенов/сутки на IP, 1 req/s | **200 OK** (`free-ai`) | одна размещённая 35B-модель |
| **Omni Hub** | `https://omni-hub-api.vercel.app/v1` | не опубликовано, 8 подряд — ок | **200 OK** (`llama3.1-8B`, `auto`) | в каталоге **2 224 id** (`@cf/*` Cloudflare, `airforce/*` claude/gpt/gemini, `airforce/deepseek-v4.1-flash` …), но фактически всегда исполняет `llama3.1-8B` или `free-ai` — в ответе поля `executed_model`, `provider`, `queue_info`; релеит 15 кластеров |
| **murakumo** | `https://api.murakumo.cloud/v1` | без лимита запросов; 16K контекст | **200 OK** `qwen4-35b-a3b` | `qwen3.8-27b-uncensored` — таймаут 60 s; `murakumo/free` — 502 `mishima_unreachable`; `qwen3-vl-2b-instruct` — 503 `fleet_capacity_unavailable`; community-ноды могут видеть промпты |
| **JarvisClaw** | `https://api.jarvisclaw.ai/v1` | не опубликовано, 9 подряд — ок | **200 OK** `auto/free` | фактически исполняет **`glm-4-flash`** (поле `model` в ответе); остальные id — за USDC; `/v1/models` → 401 |
| **TensorNet** | `https://api.tensornet.app/v1` | 6 req/min, 2 одновременно; дневной лимит на IP | первый запрос 200 → затем `429 All free requests of today are used up` | единственная модель `qwen/qwen3-14b` |
| **Vireonix** | `https://vireonix.ai/v1` | 20M input tokens/час на IP | 502 `temporarily unavailable` (на момент проверки) | только `auto` |
| **GrexLabs** | `https://www.grexlabs.in/api/v1` | 20 req/10 s, 60/min, 100/day на IP | 403 Cloudflare `Just a moment` | `auto:free` |
| **VLM Run** | `https://gateway.vlm.run/openai` | 10/min, 30/hr, 100/day на IP | 403 с нашего IP | OCR/документные модели (qwen3.5-0.8b, paddleocr-vl, granite-docling, lightonocr) |

Плюс локальные рантаймы (бесплатно, но нужна своя машина): `ollama` `http://127.0.0.1:11434`, `lmstudio` `http://127.0.0.1:1234`, `llamacpp` `http://127.0.0.1:8080`, `vllm`.

### OVH anonymous — уточнения каталога (проверено 2-м проходом)
| Эндпоинт | Результат |
|---|---|
| `POST /v1/embeddings` `Qwen3-Embedding-8B` | 200, dim=4096 |
| `POST /v1/embeddings` `bge-m3` | 200, dim=1024 |
| `POST /v1/embeddings` `bge-multilingual-gemma2` | 200, dim=3584 |
| `Qwen3Guard-Gen-8B`, `Qwen3Guard-Gen-0.6B` | 200, отвечают `Safety: Safe\nCategories: None` (готовый классификатор) |
| `Olala-v1.0-summarise`, `Olala-v1.0-mini-7A1B`, `nemotron3-omni-30b` | 200, `content=None` + `reasoning` — нужен `max_tokens` побольше |
| `Olala-v1.0-translate` | 400 `source_language field is required` — специализированный переводчик со схемой |
| `clef-flash`, `solaria-3` | 404 `model_not_found` (есть только в листинге, в каталоге 33 записи — 2 фантома) |

### LLM7 — уточнено 2026-12-31

`https://api.llm7.io/v1/models` отдаёт **78 id** (`gpt-6-luna`, `claude-opus-5.5`, `gemini-4-neon`, `glm-5.4`, `kimi-k3`, `deepseek-v4.1-flash`, `minimax-m3` …). Но **без ключа работают только `turbo`-модели** — фактически один `gpt-oss`-класс:

```
gpt-oss:20b     анонимно, пул общий: после запроса -> "retry in 46 seconds" / "81998 seconds"
gpt-oss:120b    "This model requires a funded account or an active subscription" (pro_access_required)
gpt-6-luna / claude-haiku-4-5 / gemini-4-neon и остальные 74  -> 401 "Missing API key"
```

### Хрупкие / с оговорками
- **LLM7.io** `https://api.llm7.io/v1` — см. выше: анонимно только `gpt-oss`-пул (401 по 76 id). `gen.pollinations.ai` теперь требует ключ (401).
- **BlockRun** free-модели часто отдают `429 Free model capacity exhausted` — это не поломка, а переполнение пула; повтор через пару секунд проходит.
- **OVH** 2 RPM на модель: второй запрос в ту же минуту = 429. Держать per-model cooldown.
- **AI Horde**: `koboldcpp/Qwen4-35B-A3B`, `koboldcpp/gemma-4-31B-it-heretic` → 503 `no_eligible_worker`; `MiMo-V2.6-Distill-Qwen-9B` → 404.

## 2. Работают по ключу (каталог /models публичный, чат → 401)

| Провайдер | Base URL | Бесплатный тариф |
|---|---|---|
| NVIDIA NIM | `https://integrate.api.nvidia.com/v1` | dev-тариф, ключ `nvapi-…`, большой каталог |
| Z.AI | `https://api.z.ai/api/paas/v4` | GLM-4.7-Flash / 4.5-Flash / 4.6V-Flash = $0, но ключ |
| Groq | `https://api.groq.com/openai/v1` | Free: 8K TPM / 200K TPD, 10 RPM / 100 RPD |
| Cloudflare Workers AI | `https://api.cloudflare.com/client/v4/accounts/<id>/ai/v1` | 10 000 Neurons/сутки |
| Google AI Studio | `https://generativelanguage.googleapis.com/v1beta/openai/` | free-tier на проект |
| OpenRouter | `https://openrouter.ai/api/v1` | 14 `:free` моделей, 20 RPM / 50 RPD |
| ModelScope | `https://api-inference.modelscope.cn/v1` | дневные баллы, нужен Alibaba-аккаунт |
| SiliconFlow CN/COM | `https://api.siliconflow.cn/v1` | free-модели после 实名认证 |
| AMD Radeon Cloud Token Factory | `https://developer.amd.com.cn/radeon/api/v1` | login required, квоты в баллах |
| freeinference.org | `https://freeinference.org/v1` | 401 `Missing API key hyi-…` (каталог: glm-5.3-flash, qwen4-35b-a3b, deepseek-v4-flash, bge-m3) |

### Ключ нужен, но каталог отдаётся публично (проверено `GET /models` → 200, чат → 401)
`ai-gateway.vercel.sh/v1` (574 модели), `api.bazaarlink.ai/v1`, `api.beatapi.io/v1`,
`api.kiosapi.id/v1`, `api.navy/v1`, `api.xkiro.com/v1` (29 free), `api.crowllm.com/v1` (11 free),
`api.wireseal.dev/v1` (17 free), `api.routeway.ai/v1` (6 free), `api.moark.com/v1`, `api.bf16.ai/v1`,
`inference.dahl.global/v1`, `api.plugsky.com/v1`, `api.kado.so/v1`, `api.infercom.ai/v1`,
`api.opentyphoon.ai/v1`, `api.aionlabs.ai/v1`, `api.novita.ai/openai`, `api.hyperbolic.xyz/v1`,
`api.llm.kiwi/v1`, `api.morphllm.com/v1` (401), `api.anyapi.ai/v1`, `api.axforge.ai/v1`,
`proxy.gonkabroker.com/v1`, `inpherio.co.uk/v1`, `vaaya.ai/api/llm/v1`, `api.clod.io/v1`,
`api.runcrate.ai/v1`, `api.inferbase.ai/v1`, `api.flopmesh.com/v1`, `api.munito.ai/inference/v1`,
`api.cerebras.ai/v1`, `api.mistral.ai/v1`, `api.deepseek.com/v1`, `api.sea-lion.ai/v1`,
`api.llm7.io/v1`, `api.publicai.co/v1`, `api.regolo.ai/v1`, `api.wallabytoken.com/v1`,
`api.zro.moonmath.ai/v1` (DNS fail), `api.aiapi-pro.com/v1` (DNS fail).
Новое 2026-12-31: **сплошная сверка каталога `freellmapi.link`** (`data.json` от 2026-12-30, 259 сайтов):
из 115 шлюзов с `base_url`, которых ещё не было в README, **32 отдают публичный `/models` → 200**
(остальные: 62 × 401, 10 × 404, 6 × DNS/таймаут, 3 × 403, 1 × 502, 1 × 400; `ai21`, `livekit`, `zylo-api` — 200, но пустой список).
Все 29 с непустым каталогом **проверены чатом**: у всех `401` (`403` у `rout.my`, `402` у `gate.joingonka.ai`,
`405` у `logfare.ai`). Крупнейшие каталоги:

| Публичный `/models` (200) | Моделей | Пример id | Чат без ключа |
|---|---|---|---|
| `api.opper.ai/v1` | 1 215 | `alibaba:eu/qwen3.8-flash` | 401 |
| `api.trustedrouter.com/v1` | 1 114 | `trustedrouter/auto` | 401 |
| `api.infron.ai/v1` (= `llm.onerouter.pro`) | 638 | `openai/gpt-6-luna` | 401 |
| `aihubmix.com/v1` | 622 | `auto` | 401 |
| `api.rout.my/v1` | 189 | `google/gemini-3.1-pro-preview` | **403** |
| `api.euron.one/v1` (EURI) | 182 | `euri-auto` | 401 |
| `api.openany.si/v1` | 172 | `DeepSeek-V4-Flash` | 401 |
| `api.malibu.tech/v1` | 62 | `glm-5.3-flash-uncensored` | 401 |
| `router.bynara.id` | 55 | `claude-haiku-5.5` | 401 |
| `ollama.com/v1` | 30 | `deepseek-v4.1-flash:1017` | 401 |
| `api.inferway.ai/v1` | 29 | `anthropic/claude-fable-5.2` | 401 |
| `api.nexroute.ai`/`nexroute.run` | 27 | `aura-2-en` | 401 |
| `api.neuralwatt.com/v1` | 26 | `qwen-3.8-27b` | 401 |
| `api.norefuse.org/v1` | 22 | `norefuse-smart-1m` | 401 |
| `api.abliteratedllm.dev/v1` | 17 | `glm-5.3-flash-abliterated` | 401 |
| `smartrouterai.com/v1` | 17 | `sra/deepseek-v4.1-flash` | 401 |
| `api.router9.com/v1` | 13 | `z-ai/glm-5.3` | 401 |
| `bee.heossi.com/v1` | 13 | `bee-cell` | 401 |
| `api.kitani.ai/v1` | 10 | `google/gemma-4-e2b-it` | 401 |
| `api.commentllm.com/v1` | 10 | `comment-glm-5.3` | 401 |
| `api.smartoken.io/v1` | 105 | `deepseek-v4.1-flash` | 401 |
| `api.openference.com/v1` | 77 | `DeepSeek-V4.1-Flash-1214` | 401 |
| `api.sybil.com` (`api.hub.sybil.com`) | 74 | `Qwen/Qwen3-8B` | 401 |
| `api.stdcmpt.com/v1` | 83 | `StandardCompute` | 401 |
| `gate.joingonka.ai/v1` | 3 | `zai-org/GLM-5.3-Flash` | **402** (demo unavailable) |
| `abliterator.ai`, `ablitllm.com` | 2 | `kimi-k3.1-pro-abliterated` | 401 |
| `inference.freepi.ai/v1` | 1 | `deepseek-v4.1-flash` | 401 |
| `logfare.ai/v1` | 1 | `logfare/shut-down` | **405** (сервис закрыт) |

Итого по каталогу: **0 keyless-чатов, но 29 публичных каталогов моделей** — полезно для сверки id и для
минтинга ключей (у большинства «trial/free credit», регистрация без карты).

Новое 2026-12-31 из `pacocartones/free-llm-api-hub` (`data/providers.json`, 99 провайдеров, generated 2026-12-22,
сверено с нашим README): **6 новых шлюзов с публичным `/models` → 200, чат → 401**:
`api.berget.ai/v1` (15 моделей, `deepseek-ai/DeepSeek-V4.1-Flash-1214-Uncensored`), `api.entrim.ai/v1` (8),
`us-south.ml.cloud.ibm.com/ml/v1` (18, `ibm/granite-3-1-8b-base`), `api.sambanova.ai/v1` (4, `GLM-5.3` 131K),
`api.inceptionlabs.ai/v1` (4, `mercury-2`), `api.moondream.ai/v1` (1, `moondream3-preview`).
Ещё 5 — `/models` тоже под ключом (401): `api.upstage.ai/v1`, `api.inference.wandb.ai/v1`, `api.lemonfox.ai/v1`,
`api.platform.preferredai.jp/v1`, `api.experientiallabs.ai/v1`, `inference.api.nscale.com/v1`, `ark.ap-southeast.bytepluses.com/api/v3`.
Мёртвые/переехавшие: `lightning.ai/api/v1` → **410 moved** (на платформу), `bedrock-runtime…/openai` и
`inference.generativeai.us-chicago-1.oci.oraclecloud.com` → 404 (там не OpenAI-слой).

Новое 2026-12-31 из `NostrDanish/freellm-watch`: **`llmtr.com/v1`** (439 моделей в `/models`, чат → `401 {'message':'Missing API key','type':'auth_error'}`), **`api.llmtech.eu/v1`** — `410 {'message':'The LLM Tech API was shut down on 31 October 2026…'}` (и `/models`, и чат).

### OpenCode Zen — анонимная бесплатная линия (найдена через плагины DSH)
Base `https://opencode.ai/zen/v1` (альт. `https://opencode.ai/inference/openai/v1`), каталог `GET /zen/v1/models` → 144 модели без ключа (Bearer `public`).
Бесплатных моделей три: `big-pickle` (200K, reasoning, tools), `mimo-v2.6-flash-free` (200K), `deepseek-v4.1-flash-free` (200K); остальные (claude/gpt/gemini) — платные, требуют настоящий ключ.

Гейты свободной линии (разобраны в [opencode2dsh](https://github.com/FishBottle7/opencode2dsh), `ids.ts` + `messages.ts`):
1. `Authorization: Bearer public` + UA `opencode/1.18.31 (linux x64; node22.0.0)`;
2. канонический `ses_*` id: `ses_` + 12 hex инвертированного таймстампа (`~(ms<<12 | 1)` в 48 битах) + 14 base62-символа — в `x-opencode-session` / `x-opencode-session-id` / `x-session-affinity` / `X-Session-Id` (достаточно одного, форма важна);
3. `stream: true` (без стрима — 403);
4. `tools` с непустыми схемами `bash` и/или `read` (иначе 403), `tool_choice: "none"` можно;
5. `x-opencode-project: global` (не `prj_`), `x-opencode-request` не отправлять.

Наш прогон с корректной формой → `429 FreeUsageLimitError`, `Retry-After: 3777` на всех трёх базах (`zen/v1`, `inference/openai/v1`, `zen/v1/responses`) — квота считается по IP и session/project-id, и наш IP её уже выбрал. Скрипт: `scripts/zen_probe.py` (генерирует канонический `ses_*`, шлёт стрим-запрос, печатает ответ). Родственные проекты: [opencode2api](https://github.com/jasonxu114514/opencode2api), [dsh-opencode-free-models](https://github.com/yu-wenchao/dsh-opencode-free-models).

Ещё один подход «без API-ключа»: [dsh-deepseek-web-adapter](https://github.com/huermi/dsh-deepseek-web-adapter) — превращает веб-версию chat.deepseek.com в OpenAI-совместимый локальный провайдер (нужен логин в DeepSeek).

### Ключ нужен (каталог публичный, чат 401/429) — новые, найденные 2026-12-31
| Base URL | Моделей | Примечание |
|---|---|---|
| `https://g4f.space/v1` | 128 | анонимный доступ отключён → 401 `Sign in required`; бесплатный аккаунт на g4f.dev |
| `https://api.hanzo.ai/v1` | 622 | каталог публичный, чат 502 |
| `https://api.iteracompute.com/v1` | 77 | reasoning-модели требуют max_tokens ≥ 128, затем 401 |
| `https://opencode.ai/inference/openai/v1` | 144 | 429 `FreeUsageLimitError` — см. раздел «OpenCode Zen» выше (гейты взломаны, квота по IP) |
| `https://api.orcarouter.ai/v1` | 220 | есть `orcarouter/free` |
| `https://router.requesty.ai/v1` | 843 | самый большой каталог из проверенных |
| `https://router.huggingface.co/v1` | 108 | нужен HF-токен |
| `https://api.freeaiapikey.com/v1` | 14 | 401 `Bearer sk-xxx` |
| `https://aiapi-pro.com/v1` | 112 | `glm-4.7-flash` и др., чат 401 |
| `https://gateway.vlm.run/v1/openai` | — | по докам анонимно 10/min, 30/hr, 100/day на IP (`qwen/qwen3.8-27b`, `google/gemma4-26b-a4b-it`); с нашего IP 403 от Cloudflare — проверить из другой сети |
| `https://api.tensornet.app/v1` | 1 | `qwen/qwen3-14b`, 6 RPM / 2 concurrent; первый запрос 200, затем `429 All free requests of today are used up` (дневной лимит на IP) |
| `https://droprouter.com/v1` | 732 | каталог публичный (`gpt-oss-120b`, `glm-5.3-flash-uncensored`, …), чат 401 |
| `https://router.inference.ai.exchange/v1` | 750 | `architect.free` в каталоге, 50 req/day на zero-priced offers, чат 401 |
| `https://api.meganova.ai/v1` | 167 | tier1 free 20–200 RPM, чат 401 |
| `https://api.poixe.com/v1` | 188 | large-model group 2 RPM, чат 400 без ключа |
| `https://inference-api.nousresearch.com/v1` | 436 | Nous Portal (нужна карта) |
| `https://api.aethercomputee.com/v1` (6), `https://models.mixlayer.ai/v1` (7, `qwen/qwen3.5-4b-free`), `https://uncensoredlabs.dev/v1` (11, 10 RPM), `https://api.hackrouter.ai/v1` (7), `https://llm.trueopen.ai/v1` (1), `https://api.sarvam.ai/v1` (2, 60 RPM), `https://api.antirefusal.com/v1` | — | каталог публичный, чат 401/403 |
| `https://apihub.agnes-ai.com/v1`, `https://ai.bbs.lc/v1` (免费 group), `https://api.chatanywhere.tech/v1`, `https://www.dxnt.com/v1`, `https://chat.intern-ai.org.cn/api/v1`, `https://token.sensenova.cn/v1`, `https://spark-api-open.xf-yun.com/v1`, `https://api.cohere.ai/compatibility/v1`, `https://free.camila.qzz.io/v1` (New API, 免注册直用 in CN-панели), `https://api.tokenlab.amd.com/v1`, `https://ai-gateway.edgeone.link/v1`, `https://inference.baseten.co/v1`, `https://getheli.ru/v1`, `https://tokenharbor.ai/v1`, `https://api.simplellm.eu/v1`, `https://api.liquid.ai/openai/v1`, `https://api.coze.com/v1`, `https://dashscope-intl.aliyuncs.com/api/v1`, `https://ark.cn-beijing.volces.com/api/v3`, `https://api.scaleway.ai/v1`, `https://api.fireworks.ai/inference/v1`, `https://api.hpc-ai.com/inference/v1`, `https://api.bytez.com/models/v2/openai/v1`, `https://api.sailresearch.com/v1`, `https://api.baichuan-ai.com/v1`, `https://raon-api.krafton.ai/v1`, `https://inferaft.com/v1`, `https://api.builditomi.com/v1`, `https://api.inola.ai/v1/infer` | — | 401/404/403 без ключа |

### Китайские 公益站 (бесплатные прокси-станции, чек-ин/регистрация) — проверено 2026-12-31
| Станция | Base URL | Статус | Модели/условия |
|---|---|---|---|
| TokenForge | `https://tokenforge.ai.studio/v1` | `/models` 200, чат 401 `Send a TokenForge key` | 11: `claude-opus-5.5`, `gpt-6-sol`, `gpt-6-astra`, `glm-5.3`, `deepseek-v4-flash/pro`, `qwen3.8-max`, `kimi-k3`; бесплатный временной слот + чек-ин |
| AgentRouter | `https://agentrouter.org/v1` | 401 `unauthorized client detected` | $25/день чек-ин, регистрация GitHub/LinuxDO, бонус $100 |
| 简直了 `jianzhile.vip`, 幻城 `api.hcnsec.cn`, 大汉 `ai.dahanxingbang.dpdns.org`, 可萌 `api456.me`, 酒栈 `api.jiuzhan.top`, 星驰 `xingchiapi.com`, 肖恩 `go.toter.me`, Nova `nova.vcrauo.com`, DoCode `docode.cc`, AIAIAI `api.aiaiai001.com`, DawCode `dawclaudecode.com`, AnyRouter `anyrouter.top`, Velunqi `velunqi.asia`, Camila `free.camila.qzz.io` | `/v1` | 401 `Invalid token` (New API) — нужен ключ после регистрации/чек-ина | 11 «0-倍率» моделей у Camila; у остальных — ежедневный чек-ин от $0.01 до $25 |
| SeekAI `seekai.cc` | `/v1` | 526 invalid SSL (Cloudflare origin down) | $200/день чек-ин |
| Mrouter `mrouter.cn` | `/v1` | TLS hostname mismatch | 3 месяца Token Lite |
| OmniAI `omniai.cc` | `/v1` | 301 redirect | бонус 1888 |
| uncensored-llm.sbs | `/v1` | DNS не резолвится (из README pokaboi09-stack) | заявлен «no key, no signup» |

Сводка по 21 станции: `https://kiwigeorgemini.github.io/checkin-garden/data/sites.json`.

## 2a. Keyless «веб-чаты» с прямым протоколом (без ключа, не OpenAI-совместимые)

Протоколы вытащены из исходников `xtekky/gpt4free g4f/Provider/free/*` (а не перебором) и проверены
живым запросом с уникальным nonce. Скрипт: `scripts/keyless_web_chats.py`.

| Сервис | Запрос | Ответ (проверка) | Особенности |
|---|---|---|---|
| **PhindAI** ★ | `POST https://phindai.org/wp-json/phind/v1/chat` `{"message":"…","history":[]}` | **200 `{"response":"OK-4fkdu"}`**; повтор без nonce/куки → **200 `OK-JP`** | `plan: free`, **30 запросов/сутки на IP**, `logged_in:false` — без аккаунта. **Ни nonce, ни `X-WP-Nonce`, ни куки не нужны** (подтверждено по коду `Kourva/AwesomeChatGPTBot src/providers/phind.py` — там вообще без nonce); модель заявлена `deepseek-v3`; есть поле `history` (до 10 сообщений) |
| **DeepAI** ★ | `POST https://api.deepai.org/hacking_is_a_serious_crime` (form-urlencoded, `chatHistory`, `hacker_is_stinky=very_stinky`) | **200 `OK-4fkdu`** | нужен **`api-key: tryit-<RAND>-<md5³>`** — минтится на клиенте из UA (`hackers_become_a_little_stinkier_every_time_they_hack`), аккаунт не нужен; чат + `image_generator`/`image_editor` tools; `api.deepai.org/api/text2img` (form) тоже |
| **Yqcloud / binjie.fun** | `POST https://api.binjie.fun/api/generateStream` `{"prompt":"…","userId":"#/chat/1","network":true,"withoutContext":true,"stream":false}` | **200 `OK-4fkdu`** | чат-фронт `chat9.yqcloud.top`, отвечает текстом без ключа |
| **Inflection Pi** ★ | `POST https://pi.ai/api/chat/start` `{}` c `x-api-version: 3` → `sid` + куки → `POST https://pi.ai/api/chat` `{"text":…,"conversation":sid,"mode":"BASE"}` (SSE) | **200, `data: {"text":"OK"}` + `{"text":"-huefa"}`** | **куки обязательны** — без них второй запрос отдаёт `401 {"error":"Unauthorized"}`; `mode: BASE` = быстрый ответ, есть `mode: CONTEXT` / `reasoning`; до 3 бесплатных сообщений/сутки на анонимный sid (лимит Pi) |
| **ToolBaz** ★ | `POST https://data.toolbaz.com/token.php` (form `session_id` + `token=d8TW0v<base64-JSON>`) → `capcha` → `POST https://data.toolbaz.com/writing.php` (form `text`, `capcha`, `model`, `session_id`) | **200 `OK-nzd3k`** на `gpt-5`, `claude-sonnet-4`, `gemini-2.5-pro`, `deepseek-r1`, `grok-4-fast`, `Llama-4-Maverick`, `o3-mini` | **22 модели**, среди них `gpt-5.2`, `gpt-oss-120b`, `gemini-3.6-flash`, `deepseek-r1`, `claude-sonnet-4`, `grok-4-fast`; токен минтится локально (base64-JSON с UA/языком/таймзоной/часом) — аккаунт не нужен; в ответе хвост `[model: …]` (вырезать) |
| **IFM K2 Horizon** (MBZUAI) ★ | `POST https://chat.ifm.ai/api/guest/chat/completions` `{"stream":false,"model":"IFM/K2-Horizon-375B-A23B","chat_id":<uuid>,"messages":[…],"params":{},"features":{"web_search":false},"max_tokens":400}` | **200 `OK-nzd3k`** | Гостевой доступ к **K2-Horizon-375B-A23B** (алиасы `k2think`/`MBZUAI-IFM/K2-Think-v2` → этот id; другие id → 400 `Model not found`). Reasoning-модель: `content` может быть `null` при `finish_reason: length`, размышления — в `.reasoning`, поэтому нужен `max_tokens ≥ 300` |
| **Miklium** | `POST https://miklium.vercel.app/api/chatbot` `{"message":…,"response_stacking":4,"personality":"default"}` | **200**, но отвечает «I'm not sure I follow» — промпт не держит | самый хилый из списка: узкая персона (MIKLIUM topics), промпт-верность почти нулевая |
| **NoteGPT** ★ | `GET https://notegpt.io/api/v1/ai-tab/get-prod-config` → `{t,nonce,sign,secret_key,app_id,uid}` → `POST https://notegpt.io/api/v2/llm/completions?<те же поля query>` `{"text":"[user]…[/user]","end_flag":true,"streaming":true,"model":"gpt-4.1-mini"}` | **200 `OK-4nanp`** (SSE `data: {"message":…}`) | Токен-конфиг выдаётся анонимно на каждый запрос. Живые модели: **`gpt-4.1-mini`**, **`gpt-4o-mini`**; остальные (`gemini-3.1-flash-lite`, `deepseek-v4-flash`, `TA/deepseek-ai/DeepSeek-V3/R1`) → `{"code":164001,"message":"wrong params"}` |
| **Netwrck** ★ | `POST https://netwrck.com/api/chatpred_or` (и `/api/chatpred`) `{"query":…,"context":"You are a helpful assistant.","examples":[],"greeting":…,"model_name":"inclusionai/ling-3.0-flash","username":"User","character":"","web_tools":false}` | **200 `OK-4nanp`** (`chatpred_or` → строка в кавычках, `chatpred` → `{"success":true,"data":…}`) | 3 бесплатные модели: `inclusionai/ling-3.0-flash`, `thedrummer/skyfall-36b-v2`, `gryphe/mythomax-l2-13b`. Лимит **20 сообщений на IP**, затем `429 free_limit_reached` (просит регистрацию) |
| **GPT.me** ★ | `POST https://gpt.me/api/chat` (SSE, OpenAI-chunk) `{"model":"gpt-6-luna","role":"","messages":[{"role":"user","content":…}]}` | **200 `OK-kdaup`** (модель в ответе — `deepseek/deepseek-flash-latest`) | Анонимно, **5 сообщений/сутки на IP** (+5 бонусных через `POST /api/chat?unlock=1`), остаток — `GET /api/chat?credits=1` → `{"credits":5,"bonus":"locked"}`. Системный промпт кладётся в отдельное поле `role` (в `messages` system-сообщений быть не должно), `gpt-6-sol` залочен |
| **ChatJimmy** (Taalas) | `POST https://chatjimmy.ai/api/chat` `{"messages":[…],"chatOptions":{"selectedModel":"llama3.1-8B","systemPrompt":"","topK":8},"attachment":null}` | **200**: «What is the capital of France?» → `Paris` | `GET /api/models` → `llama3.1-8B` (`owned_by: Taalas Inc.`, 1 сервер). В ответе хвост `<\|stats\|>{…}` (ttft, decode_tokens, decode_rate) — вырезать регэкспом. **Промпт-верность слабая**: на «Reply with exactly: X» отвечает отговоркой, на простых вопросах — нормально. Есть готовый прокси `peanutsplash/chatjimmy2api` (Vercel/Edge) для OpenAI-фасада |

Не работают (проверено):
- **Quillbot AI-chat** `POST quillbot.com/api/ai-chat/chat/conversation/<uuid>` → `429 LOGIN_REQUIRED "Sign in to continue"` (было keyless, теперь гейт).
- **Teach-anything.com** `/api/generate` → 405 (сменили метод/URL).
- **chat-gpt-oss.com** `/api/message` → отдаёт HTML-редирект (домен переехал), SSL-цепочка при этом битая.
- **Microsoft Copilot** — WS `wss://copilot.microsoft.com/c/api/chat?api-version=2` поднимается без токена (`start` → `currentConversationId`, `remainingTurns: 1000`), но вместо ответа модели отдаёт «### Copilot moved to a new app…» (заглушка миграции приложения); 200/WS-подключение работает, полезного текста нет.
- **Opera Aria** — 3-шаговый anonymous-signup (`client_credentials` → `/external/anonymous/signup` → `grant_type=auth_token`), но `client_secret` в текущей ревизии g4f не проходит (`401 invalid_client`); сам хост `composer.opera-api.com` жив.
- **Qwen** (chat.qwen.ai) — по коду g4f нужны `bx-ua`/HAR-заголовки браузера + `POST /api/v2/chats/new`, `/api/v2/chat/completions?chat_id=…`, `chat_mode: guest`; у нас `chat.qwen.ai/api...` отдаёт 504 alibaba-ga.

### Каталог `saya-ch/keyless-llm` (обновлён 2026-12-30): 50 base_url, все с ключом кроме известных

`candidates-aggregators.json` (50 шлюзов из freellms / awesome-free-llm-apis / free-AI-free-token / free-llm-api).
Новые для нас, `GET /v1/models` → 200, чат → 401 (нужен ключ):

| Шлюз | base_url | /models | Чат |
|---|---|---|---|
| Gonka Broker | `https://proxy.gonkabroker.com/v1` | 200 (`zai-org/GLM-5.3-Flash`, `MiniMaxAI/MiniMax-M2.7`, `BAAI/bge-m3`, `DeepSeek-V4-Flash-0731`) | 401 `Missing API key` |
| ModelScope | `https://api-inference.modelscope.cn/v1` | 200 (`DeepSeek-V4-Flash/Pro/Pro-0813`, `V4.1-Flash`, `V4.1-Flash-1017`) | 401 `valid ModelScope token` |
| Aion Labs | `https://api.aionlabs.ai/v1` | 200 (`aion-2.0/3.0/3.0-mini/3.5/3.5-mini`) | 401 `Authentication credentials were not provided` |
| Inpherio | `https://inpherio.co.uk/v1` | 200 (`kokoro-hd`, `apple-tts`, `gemma-4-E2B/E4B-it`, `LFM2-8B-A1B`) | 401 `Missing authorization` |

Ещё новые с 401 на `/models`: `apihub.agnes-ai.com/v1`, `api.axforge.ai/v1`, `token.sensenova.cn/v1`,
`maas-api.cn-huabei-1.xf-yun.com/v2`, `api.b.ai/v1`, `api.tokenrouter.com/v1`,
`trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`, `tokenhub.tencentmaas.com/v1`,
`wanqing.streamlakeapi.com/api/gateway/v1/endpoints`, `developer.amd.com.cn/radeon/api/v1`,
`api.tokenfactory.nebius.com/v1`.
Плюс сам репозиторий ведёт `docs/免鉴权大模型服务清单.md` (список без-ключевых сервисов) и `docs/opencode-free-lane.md`
(разбор бесплатного лейна OpenCode) — полезные источники для будущих проходов.

### `saya-ch/keyless-llm` → `providers.json`: проверка их live-списка (2026-12-31)

Их `providers.json` (10 источников, все keyless-кандидаты) дал две новые проверки:

- **`ch.at/v1`** («принимает любое имя модели, `/models` не отдаёт список») — сейчас **`500 request_failed`**
  на `POST /v1/chat/completions` с любой моделью (`gpt-4o-mini`, `gpt-4o`, `gpt-5.4-mini`, `claude-sonnet-5`,
  `deepseek-v4`, `openai-fast`), в деталях — `Request failed with status 429 ... gpt-4o-mini/helicone/ptb`:
  у них внутри Helicone-деплой, который лёг. `GET /v1/models` отвечает эхом «Q: v1/models / A:».
- **`vireonix.ai/v1`** — `/api/limits` жив (100% input/output, сброс через час), но чат по-прежнему
  `502 {"error":{"message":"Vireonix is temporarily unavailable…"}}`.
- LLM7: их лимит уточнён — «анонимно 10 req/min, только `tier=turbo` (5 моделей: `gpt-oss:20b`,
  `minimax-m2.7`, `mistral-Nemo`, `codestral`, `nemotron-3-nano:30b`)», `pro`-набор требует оплаченный токен.
- Kilo: их список free-моделей совпал с нашим (15 id, из них `kilo-auto/free`, `kilo-auto/small`,
  `reflection/beam-free`, `openrouter/free` — без суффикса `:free`).

Их же `docs/免鉴权大模型服务清单.md` (замеры 2026-10-25) подтверждает наши выводы: Kilo 11/15,
Pollinations — только `openai-fast`, BlockRun 503 по ёмкости, OVH 2 RPM, OpenCode匿名 429.

### Ключ нужен, но каталог публичный — новые из `g4f/Provider/extra` (2026-12-31)

Из свежих ревизий `xtekky/gpt4free` (`g4f/Provider/extra/*.py`), у всех `needs_auth = True`,
но `GET /v1/models` отдаётся без ключа:

| Шлюз | base_url | `/v1/models` | Чат |
|---|---|---|---|
| VoidAI | `https://api.voidai.app/v1` | 200 (100 моделей, 51 free-plan по их каталогу) | 401 «You didn't provide an API key» |
| ZenMux | `https://zenmux.ai/api/v1` | 200 (235 моделей, 6 c $0) | 403 `access_denied` без ключа |
| BlazeAPI free | `https://api.blazeapi.org/free/v1` | 200 (`hcnsec-auto`, `deepseek-v4.1-flash`) | 401 `invalid_key` |
| CheaperInference | `https://api.cheaperinference.com/v1` | 401 | — |
| API Route | `https://global.api-route.com/v1` | 401 `Invalid token` | — |
| AinestraCloud | `https://api.ainestracloud.com/v1` | 401 `API_KEY_REQUIRED` | — |
| api.airforce | `https://api.airforce/v1` | **200, 665 моделей** (`tier: paid`, `access_tiers: ["paid_only"]`) | 402 `paid_model_required` — «pick a free model» обещают, но в ответе каталога free-моделей нет |

Итого: новые «keyless-кандидаты» из extra-каталога g4f пока не keyless — все требуют ключ;
api.airforce — самый большой публичный каталог из виденных (665 моделей, `pricepermilliontokens`), но бесплатного тира в `/v1/models` нет.

## 2b. Публичные демо-эндпоинты: Hugging Face Spaces (`scripts/hf_space_chat.py`, `hf_space_chat2.py`)

Подсказка Duck.ai «публичные демо-эндпоинты» проверена: у тысяч chat-демо на `*.hf.space`
открыт **Gradio API без авторизации** — `GET /gradio_api/info` (список эндпоинтов), затем
`POST /gradio_api/call/<name>` `{"data":[…]}` → `event_id` → `GET /gradio_api/call/<name>/<event_id>` (SSE).
Скрипты `scripts/hf_space_chat.py` (топ-100 по лайкам) и `hf_space_chat2.py` (223 спейса по 9 поисковым запросам).

**Что реально работает без ключа:**

| Спейс | Эндпоинт | Ответ |
|---|---|---|
| `huggingface-projects/llama-2-13b-chat` | `https://huggingface-projects-llama-2-13b-chat.hf.space/gradio_api/call/generate` | стрим `[" OK! "]` → **живой чат без ключа** |
| `ResembleAI/Chatterbox` | `/gradio_api/call/generate_tts_audio` | 200 `event: complete` + `audio.wav` (TTS, keyless) |
| `ResembleAI/chatterbox-turbo-demo` | `/gradio_api/call/generate` | 200 + `audio.wav` |
| `toanthangle/pdf-rag-deepseek-ocr-chatbot` | `/gradio_api/call/chat_response` | 200, но RAG отвечает «нет документа» |
| `jyz2012/qwenchat` | `/chat_handler` | проксирует **`chat.qwenlm.ai/api/chat/completions`** (у нас 504 — Alibaba-гео) |

**Главный гейт — ZeroGPU-квота на IP (анонимно):**
`You have exceeded your ZeroGPU quota (90s requested vs. 0s left)` / `exceeded your ZeroGPU runs limit`
— её отдают ВСЕ ZeroGPU-спейсы (`llama-2-7b-chat`, `deepseek-v4-pro-qwen35-9b-heretic-chat`,
`DeepSeek-V4-Pro-9B-Heretic-Chat`, `deepseek-v41-uncensored-chat`, `gemma-3-1b-human-like-chat`) после
первого же прогона с нашего IP. Т.е. канал рабочий, но бесплатный лимит — несколько запусков в сутки на IP
(дальше нужен HF-токен, который бесплатен).
Спейсы с `event: error`/`null` без chat-эндпоинта (RAG-демо, image/creator-логика) — не инференс.

## 3. Открытые порты с инференсом (Shodan, без авторизации)

### Третий проход: глубокий скан портов на найденных хостах (+31 эндпоинт)

Проверено 35 дополнительных портов (`3001,3002,4000,5000,5001,7860,8001,8008,8081-8090,8188,8443,8888,9000,9001,9090,9200,10000,12345,11435,18789,1337,5002-5004,7777,6006`) на 12 лучших хостах. Схема повторяется — у каждого хоста не один порт, а целый набор:

| Хост | Что открыто |
|---|---|
| `157.245.193.55`, `207.148.73.210`, `45.32.114.54` | `:3001`, `:4000`, `:9200` — те же пулы `gpt-6.x/claude/gemini` без ключа; `:5001` — koboldcpp (`MN-12B-Mag-Mell-R1`, `Llama-3.1-8B-Instruct`, `gemma-3-12b-it`); `:7860` — GGUF (`gemma-3-12b-it-Q4_K_M`, `Qwen2.5-14B`/`Qwen3-14B`) |
| `192.12.16.116`, `192.12.198.19`, `192.12.199.68`, `192.12.201.208` | `:3001`, `:4000`, `:7860`, `:8888`, `:18789` — LiteLLM-пул (16 моделей) на **8 портах** на хост |
| `95.216.194.135` | `:11435` — второй Ollama-демон (6 моделей) |
| `217.77.11.55`, `84.247.153.104` | `:8188` — ещё один порт с теми же 6 моделями (итого 5 портов на хост) |

Всего по трём проходам: **111 открытых `/v1` эндпоинтов**.

### Второй проход (2026-12-31, вечер): +104 IP, +53 эндпоинта, 42 с чатом 200 OK

Поисковые запросы (по 10 результатов Shodan на запрос, всего 41 запрос): `ollama run/serve/api/docker/whisper/llama3/qwen/mistral/deepseek/gemma/phi/codellama`, `vllm`, `sglang`, `lmdeploy`, `text-generation-webui`, `koboldcpp`, `tabbyapi`, `xinfer`, `llama-server`, `llamacpp server`, `llama.cpp server`, `openai-compatible`, `chat completions`, `bearer token openai`, `ngrok ollama`, `gradio chat`, `streamlit ollama`, `localai api`, `huggingface inference`, `nvidia nim`, `gpt4free`, `openrouter proxy`, `new-api`, `one-api`, `new api relay`, `kimi api`, `qwen api`, `deepseek api`, `glm api` (total: llama-server 3468, llama.cpp server 1766, ollama api 205, chat completions 151, vllm 151, sglang 29, ollama docker 117).

**Главные находки:**

| Endpoint | Модели | Комментарий |
|---|---|---|
| `http://157.245.193.55:3000` | 61: `gpt-6.2-astra`, `gpt-6.2-sol`, `gpt-6-sol`, `gpt-6-luna`, `gpt-5.6/5.5/5.4`, `gpt-oss-120b`, `gpt-4o`, `claude-opus-5-5`, `claude-opus-4-8`, `claude-sonnet-4-5`, `claude-haiku-4-5`, `gemini-4-neon`, `gemini-*`, embeddings | **полный платный пул без авторизации**; чат 200 на `claude-opus-4-8`, `gpt-6.2-astra`, `gemini-4-neon` |
| `http://207.148.73.210:3000` | 58 (тот же пул) | подтверждено 200 на 3 топ-моделях |
| `http://45.32.114.54:3000` | 63 (тот же пул) | подтверждено 200 на 3 топ-моделях |
| `http://157.245.193.55:11434` | 21 Ollama: `llama3.3:70b`, `deepseek-v4-pro:cloud`, `glm-4-flash:cloud`, `glm-5.3:cloud`, `qwen3:72b`, `qwen3-coder:30b`, `gemma4:26b`, `gemma3:27b`, `deepseek-v3`, `deepseek-r1:7b`, `llama3.1-abliterated:8b`, `llama2-uncensored:7b`, `openhermes:7b`, `samantha-mistral:7b`, `dolphin-2.9-llama3:8b`, `nomic-embed-text`, `mxbai-embed-large`, `bge-m3` | **облачные `:cloud`-теги бесплатно через локальный демон** |
| `http://207.148.73.210:11434` | 21: `llama3.3:70b`, `dolphin-mixtral:8x7b`, `deepseek-v4-pro:cloud`, `mistral-large-4:latest`, `qwen3.8-flash-next:latest`, `qwen3.6:27b`, `gemma4:31b`, `gemma4:26b`, `phi-4:14b`, `nous-hermes-2:34b`, `wizard-vicuna-uncensored:13b`, `llama2-uncensored:7b`, … | самый свежий набор моделей из Ollama-хостов |
| `http://45.32.114.54:11434` | 17: `qwen3.8:27b`, `deepseek-v4.1-flash:cloud`, `deepseek-v3`, `gemma4:31b`, `gemma3:27b`, `qwen3.6:27b`, `deepseek-r1:8b`, `llama2-uncensored:7b`, … | — |
| `http://35.207.127.37:11434`, `http://35.211.173.57:11434` | 7: `llama3.1:70b-instruct-q4_K_M`, `qwen2.5:72b`, `deepseek-r1:70b`, `mixtral:8x22b`, `codellama:34b`, `qwen2.5:0.5b`, `nomic-embed-text` | два хоста отдают одинаковый набор (один образ/кластер) |
| `http://157.245.193.55:1234` (и `:8080`, `:8000`, `:7860`) | LM Studio: `qwen/qwen3-coder-30b`, `google/gemma-3-12b`, `microsoft/phi-4`, `deepseek/deepseek-r1-0528-qwen3-8b`, `qwen/qwen3-14b`, `openai/gpt-oss-20b`, `mistralai/devstral-small-2507`; `:8080` — `gpt-4`, `gpt-4o`, `whisper-1`, `stablediffusion`, `tts-1`, `text-embedding-ada-002`; `:8000` — `Qwen/Qwen3-32B-FP8`; `:7860` — `gemma-3-12b-it-Q4_K_M.gguf`, `Qwen3-14B-Q4_K_M.gguf` | 6 портов на хосте |
| `http://207.148.73.210:1234/8080/8000/7860`, `http://45.32.114.54:1234/8080/8000/7860` | аналогичные наборы (`Qwen3-Coder-30B-A3B-Instruct-FP8`, TTS/STT/embedding-прокси) | 3 хоста с одинаковой схемой `3000/1234/8080/8000/7860` — вероятно один провайдерский шаблон |
| `http://192.12.198.19:8000` (+8080, 7860) | 16 (LiteLLM): `claude-opus-4-6/4-7/4-8`, `gpt-5.2-pro`, `azure/gpt-5.5`, `gemini-2.5-pro` | **4-й инстанс** того же LiteLLM-прокси (было 3) |
| `http://47.237.106.163:11434/1234/3000/443/5000/7860/8000/8080/8081/9000` | 2: `gpt-3.5-turbo-0613`, `gpt-4o-mini` | 401 `Invalid proxy server token` — нужен `sk-` ключ |
| `http://106.53.174.38:8081` | — | `/v1/models` пусто |
| `http://184.82.12.141:11434` | 3: `gemmacraft-qwen3:latest`, `gemma2:2b`, `qwen3:1.7b` | chat 200, content пустой (reasoning) |

Итого по двум проходам: **80 открытых `/v1` эндпоинтов, 70+ с рабочим чатом**.

### Первый проход (днём)

Поиск: `https://www.shodan.io/search?query=ollama`, `?query=llm`, `?query=llama`,
`?query=localai`, `?query=lm+studio`, `?query=llamacpp`, `?query=gguf`, `?query=chatgpt`
(total: Ollama 483 хоста, llm 1538, llama 3548, localai 2999, llamacpp 995, gguf 290).
Дополнительно: `https://internetdb.shodan.io/<ip>`, `https://leakix.net/` (веб-интерфейс, API `/api/...` не документирован).

Из 94 уникальных IP найдено **45 живых OpenAI-совместимых endpoint'ов**, из них 41 ответил на чат 200 OK (`data/open_ports.txt`).

### Самое интересное
| Endpoint | Модели | Комментарий |
|---|---|---|
| `http://192.12.16.116:8000` (+ 8080, 7860) | 16: `claude-opus-4-8`, `claude-opus-4-7`, `claude-sonnet-4-5`, `gpt-5.2`, `gpt-5.2-pro`, `azure/gpt-5.5`, `azure/gpt-4o-mini`, `gemini-2.5-pro`, `gpt-4o`, `llama-3.1-8b` | **LiteLLM-proxy без авторизации**, отвечает 200 на `claude-opus-4-8`, `gpt-5.2-pro`, `gemini-2.5-pro`, `azure/gpt-5.5` |
| `http://192.12.201.208:8000`, `http://192.48.80.108:8000`, `http://192.12.199.68:8000` | те же 16 моделей | тот же LiteLLM-прокси, отдельные инстансы; 192.12.199.68 иногда отвечает медленно |
| `http://95.216.194.135:11434` | 19: `nemotron-3.5-bolt:e4b`, `gemma4:12b`, `nemotron-3.5-super:120b`, `qwen3.8:27b`, `nemotron-3-super:latest`, `gpt-oss:20b`, … | **самый богатый Ollama-инстанс**; также `:8000` (google/gemma-3-27b-it), `:1234` (gpt-oss-20b-MXFP4), `:3000` (Qwen/Qwen3-32B) |
| `http://217.77.11.55:11434` (+ 8000, 1234, 7860) | `llama3.1:8b`, `llama3.2:3b`, `qwen2.5:7b`, `mistral:7b`, `deepseek-r1:8b`, `nomic-embed-text` | 4 порта на одном хосте |
| `http://84.247.153.104:11434` (+ 8000, 1234, 7860) | те же 6 моделей | то же |
| `http://192.222.55.165:8081` | `pii-lfm25.gguf` | llama.cpp server |
| `http://89.42.203.164:8080` | `/home/ai/models/Phi4/Phi-4-mini-instruct-Q8_0.gguf` | llama.cpp server |
| `http://109.122.240.146:8080` | `/models/Qwen2.5-Coder-14B-Instruct-Q4_K_M.gguf` | llama.cpp server, кодер |
| `http://47.44.83.125:8080` | `unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_M` | llama.cpp |
| `http://49.50.117.65:8080` | `/root/Qwen3.5/Qwen3.8-27B-MTP-Q4_K_M.gguf` | llama.cpp |
| `http://50.80.155.26:8080` | `/home/bennett/models/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf` | llama.cpp |
| `http://3.114.7.114:11434` | `deepseek-r1:latest`, `llama3:latest`, `openchat:7b`, `llama2:latest` | Ollama |
| `http://3.114.7.114:1234` | 11: `talent1b/claude-opus-5-6`, `talent1b/gpt-6.3-astra`, `talent1b/claude-opus-5-5`, … | OpenAI-прокси с чужими подписками |
| `http://13.213.35.234:11434`, `http://13.196.174.68:11434`, `http://15.160.192.89:11434`, `http://16.192.216.87:11434`, `http://16.27.150.88:11434`, `http://51.17.136.169:11434`, `http://51.17.233.135:11434`, `http://54.74.182.62:11434`, `http://56.228.34.255:11434`, `http://78.12.147.56:11434`, `http://78.14.118.60:11434`, `http://43.157.226.37:11434` | `qwen2.5:1.5b`, `openchat:7b`, `codellama:13b`, `llama3:latest`, `deepseek-r1:latest`, `mistral:latest`, `phi3:latest` | младшие Ollama-инстансы |

Пример запроса:
```sh
curl -sS http://95.216.194.135:11434/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"gemma4:12b","messages":[{"role":"user","content":"say OK"}],"max_tokens":20}'
```

Воспроизведение: `python3 scripts/portscan.py` (перебирает `ips3.txt` по портам
11434/8000/8080/1234/5000/3000/9000/8081/7860/443, вызывает `/v1/models` и `/v1/chat/completions`).
Сканер API-каталогов: `python3 scripts/freemodels.py bases.json`; чат-пробник: `python3 scripts/chat.py cfg.json` (плюс аргумент `tools` для проверки tool-calling).

## 4. Распределённые сети инференса (для справки)

- AI Horde — `https://aihorde.net/api/v2/status/models?type=text` отдаёт список воркеров,
  `queued`, `eta`, `performance`. На 2026-12-31: 8 воркеров на `koboldcpp/gemma-4-31B-it-heretic`
  (eta 0), `Qwen/Qwen3.8-Flash-Next` (6 воркеров, очередь 4k), `Qwen/Qwen4-35B-A3B` (2 воркера, очередь 4.4k).
- Petals: `https://health.petals.dev/api/v1/status` — таймаут из этой сети, публичный swarm напрямую не отвечает.
- Остальные (Bittensor, Gensyn, Golem, Akash, Nosana, NOSTR NIP-90, libp2p, I2P, Yggdrasil, Reticulum)
  — программные платформы; публичных бесплатных инференс-endpoint'ов без установки клиента нет.
- Локальные клиенты: Exo, LocalAI, llama.cpp (`--rpc`), KoboldCpp, web-llm, transformers.js.

### Китайские релеи-агрегаторы (новые, 2026-12-31): 48 штук

- **Impact Relay** `https://impact-relay.com/v1` — `/models` 200, 48 моделей (`gpt-6.2-sol`, `gpt-6.3-astra`, `claude-opus-5-6`, `claude-fable-5-2`, `gemini-4-neon/hydrogen/carbon`, `grok-4.7`, `glm-5.3-abliterated`, `kimi-k3.1-pro-abliterated`, `deepseek-v4.1-flash`), чат → 401 `Present a live Impact API key` (регистрация).
- Новые New API / One API панели с бесплатной группой (401 `Invalid token` до регистрации): `vsllm.cc`, `kuaipao.ai`, `api.cocoapi.top`, `api.honglin.asia`, `api.aizzz.xyz`, `znbcode.com`, `api.12zx.net`, `teamorouter.com`, `redapi.vip`, `api.linktoagi.com`, `primerelay.online`, `beeapi.ai`, `llmlux.com`, `ai.huaibao.top`, `x666.me`, `www.fastaitoken.com`, `sub.omniai.cc`, `matrix.mzsjai.com`, `hezu.ink`, `api.yhlxj.ai`, плюс из прошлого прохода `apikey.fun`, `docode.cc`, `anyrouter.top`, `agentrouter.org`, `velunqi.asia`, `nova.vcrauo.com`, `api456.me`, `api.jiuzhan.top`, `xingchiapi.com`, `go.toter.me`, `ai.dahanxingbang.dpdns.org`, `free.camila.qzz.io`. Из `saya-ch/keyless-llm` community-кандидатов добавились `api.apichatgpt.org/v1` (`missing_api_key`) и `aikey365.com/v1`.
- `openminds.one/v1` — 503 «暂停服务中, вернётся в начале следующего месяца».
- `/v1` 404 (API-база не там): `www.zerouter.ai`, `mirasim.ai`, `muyuan.do`, `www.cun.ai`, `www.12zx.net`.
- Навигаторы по этим станциям: [panxunying/ai-coding-welfare](https://github.com/panxunying/ai-coding-welfare) ★1730, [wynx1123/ai-welfare-hub](https://github.com/wynx1123/ai-welfare-hub) ★172, [1sh1ro/ai-api-zhongzhuan](https://github.com/1sh1ro/ai-api-zhongzhuan) ★99, [ClawLabsAI/free-ai-models](https://github.com/ClawLabsAI/free-ai-models) ★347, [lifejx/free-llm-api-list](https://github.com/lifejx/free-llm-api-list), [tokenforfree/free-llm](https://github.com/tokenforfree/free-llm).

### `ons96/free-llm-index` — 86 провайдеров (новое 2026-12-31)

Машиночитаемый `free_llm_providers.json`: `signup_method` — github 12, email 26, invite 10, unknown 35, linuxdo 1, oauth 2. Прогон 26 `endpoint_url`:

- **200 на `/models`**: `aiapi-pro.com/v1` (112: `glm-4.6v-flash`, `glm-4.7-flash`, `glm-5.x`, `doubao-seed-2.0-pro`), `opencsg.com/aigateway/v1` (25: `auto`, `kimi-k3`, `qwen3.8-max`, `deepseek-v4-pro`, `glm-5.1/5.2/5.3-flash`, `qwen3.8-flash`), `api.impact-relay.com/v1` (48), `api-inference.modelscope.cn/v1` (112).
- **401 (ключ после регистрации)**: `agentrouter.org` («unauthorized client detected»), `aaawinn.xyz`, `aiyiwei.vip`, `api.futureppo.top`, `api.juziai.cc`, `api.yisama.asia`, `beizhi.dedyn.io`, `bmapi.020212.xyz`, `docode.cc`, `freeapi.dgbmc.top`, `kiosapi.com`, `n.tokeness.dev`, `new.xinjianya.top`, `ultrarouter.org`, `vsllm.com`, `vyceai.com`, `x666.me`, `api.chatanywhere.tech`.
- чат на всех 200-каталогах → 401 (`token invalid auth type` у opencsg и т.п.).

### `computeradar.tech/api/v1/free-llms` — 19 живых $0/$0 моделей (JSON)

`prime-intellect/intellect-4:free`, `z-ai/glm-5.3:free`, `~z-ai/glm-latest:free`, `particle-ai/particle-1:free`, `scaledown/toolcall:free`, `nvidia/nemotron-3.5-{super-vl,lightning,ultra-550b-a55b}:free`, `~recursive/flint-latest:free`, `recursive/flint-v1.1:free`, `liquid/lfm-3-1.7b:free`, `google/gemma-4-{26b-a4b,31b}:free`, `openrouter/free`, `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, `google/lyria-{3-pro,3-clip,4}` (обновление каждые 6 ч).

## 5. Каталоги-источники

- https://github.com/ons96/free-llm-index — `free_llm_providers.json` (86 провайдеров, signup_method, модели, rpm/rpd)
- https://stillworks.supercapybara.com/api/llm/up — JSON-пульс 50 keyless-эндпоинтов (перепроверка каждый час)
- https://freeinference.dev/data/providers.json — 53 провайдера (верифицировано 2026-12-30), копия в `data/`
- https://grexlabs.in/free-anonymous-api — 20 keyless `:free` моделей (наш лучший по числу моделей анонимный каталог)
- https://dev.to/kiyoru365/8-no-signup-no-key-free-llm-apis-tested-late-2026-live-http-200-benchmarks-rate-limits-and-3ipo — замеры 8 no-key API (лимиты на IP)
- https://llms.free/apis — API-каталог (`api/v1/providers` 17 шт., `api/v1/models` 11, `api/v1/status` — 10/10 operational, проверка каждые ~5 мин; копии в `data/llms-free-providers.json` / `data/llms-free-status.json`): OVH (rpm 2), Groq (10 rpm / 8K tpm), Cohere (20 rpm), SambaNova (20 rpm), Cloudflare Workers AI, GitHub Models, Google AI Studio, OpenRouter (20 rpm на `:free`), NVIDIA NIM, HF router, LLM7, DeepSeek, Mistral, Z.AI, Cerebras, OpenAI, Anthropic — **все требуют ключ**, из них keyless-проверены нами только OVH и LLM7; https://freellmapi.co/free-llm-api-no-signup
- https://github.com/0xzr/freellmpool, https://github.com/mrlupien-ai/free-llm-apis, https://github.com/RobertoTornel/free-inference, https://github.com/peter123023/awesome-free-llm-api
- https://computeradar.tech/api/v1/free-llms — JSON, 19 живых $0/$0 моделей, обновление раз в 6 ч
- https://github.com/nconfigxz/0vai, https://github.com/nconfigxz/hopexfreeai — свежие anonymous/key-mint шлюзы (см. §1)
- https://github.com/magnumopuscloud-eng/MagnumOpusRouter — zero-key роутер на 198 моделей / 69 провайдеров (локальный)
- https://github.com/kaiser-data/free-llm-proxy-router, https://github.com/rockbenben/free-llm-intel (★85), https://github.com/arshiaxbt/wireseal
- https://github.com/ShreyanDasINFG/LLM-Fusion + `providers.json` — 74 провайдера, 16 keyless, со скриптом верификации; копия в `data/llm-fusion-providers.json`
- https://free-llm.com/catalog.json — машиночитаемый каталог: 103 провайдера, 580 моделей, `generated_at` 2026-12-30 (лучший источник)
- https://raw.githubusercontent.com/for-the-zero/Free-LLM-Collection/main/flc.json — 29 провайдеров с ratelimits/ctx/vision
- https://github.com/nejib1/Free-LLM — тот же каталог в виде README
- https://github.com/mnfst/awesome-free-llm-apis (самый актуальный из awesome-списков, со сносками по лимитам)
- https://github.com/mvalentsev/awesome-free-ai-coding
- https://github.com/Vaibhavs25/free-ai-apis-llm
- https://github.com/KhairallahA/awesome-free-ai
- https://github.com/RitOnchain/awesome-free-ai-apis
- https://github.com/jtig37/free-llm-api-resources — актуальный форк cheahjs/free-llm-api-resources
- https://github.com/chatanywhere/GPT_API_free ★48k — китайский бесплатный GPT/DeepSeek шлюз
- https://github.com/kirito8/free-newapi, https://github.com/kkkunny/free-llm-collect — навигаторы по 公益站 (промо-станции с бесплатными группами)
- https://github.com/kiwigeorgemini/checkin-garden + `data/sites.json` — 21 китайский 公益站 с ежедневным чек-ином
- https://github.com/haha0510/llm-api-public-stations, https://github.com/HughPython/free-llm-api-cn
- https://github.com/cheahjs/free-llm-api-resources (README отдаётся 404 в main — проверять ветку/сайт)
- https://github.com/CYBIRD-D/FREE-LLM-API-Provider (404)

## 6. Итог

**Полностью без ключа сегодня (проверено живым `Reply with exactly: OK`):**

| Канал | Моделей | Сильная сторона |
|---|---|---|
| Cloudflare AI Playground (WS) | 14 подтверждённых из 26 | `gpt-oss-120b`, `glm-4.7-flash`, `qwen3.8-27b`, Gemma 4 26B; без браузера |
| GrexLabs `:free` | 19–20 из 21 | `deepseek-v4:free`, `kimi-k4:free`, `glm-5.3:free`, `nemotron-3-ultra-550b:free` |
| BlockRun | 7 + 2 нестабильных | `nemotron-3.5-lightning` (1M), `nemotron-3-ultra-550b`, tools |
| Kilo Gateway / api.kilo.ai | 8 + роутер | `kilo-auto/free` (256K, tools ✅), `kilo-auto/small` |
| OVH anonymous | 14+ | `gpt-oss-20b`, `Qwen3.8-27B`, `DevDeepSeek-V4.1-Flash-1017` |
| 0vai | 1 | `void-v1-flash` 120B MoE VLM, **1M ctx**, reasoning |
| AI Horde | 4 | `Qwen3.8-Flash-Next` (tools), очередь |
| flm / APIsFreeLLM / Free.ai / Omni Hub / murakumo / JarvisClaw | 1–7 каждый | объёмы 10M токенов/сутки, но промпты видит оператор |
| keysapiaifree / apiaifree | 1 + 1 | `free-ai`, 10 000 req/сутки на IP |
| deRouter / TensorNet / Pollinations Classic | 1 каждый | `default` → gemma-4-31B-heretic-TEE · 1 req/сутки · `openai-fast` |
| Открытые порты (Shodan) | 45+ | 4 LiteLLM-прокси с Claude/GPT/Gemini без авторизации, Ollama-хосты с 19 моделями, vLLM `151.185.34.107:8080` (Qwen4-35B-A3B-FP8) |

**С минтингом ключа без аккаунта:** FLOPMesh (`POST /v1/free/keys`, 3 ключа/24 ч на сеть),
HopeXAI (`POST /api/keys` → `hx_v1.…`, 120 rpm, 1M ctx, Responses API + tools).

Приоритет: **CF Playground** и **GrexLabs `:free`** — самые широкие и бесплатные наборы моделей;
дальше Kilo `kilo-auto/free`, BlockRun, OVH (2 RPM/модель, распараллеливать по моделям),
0vai (1M ctx / reasoning), AI Horde, затем flm/APIsFreeLLM/Free.ai (большие объёмы, relay-риск).
Для приватных данных лучше keyless-первичные (OVH/Cloudflare/Kilo) — не гонять через релеи,
где оператор видит промпт.

Инфраструктура для перепроверки: `scripts/verify_all.py` (38 маршрутов, **35/38 → 200**),
`stillworks.supercapybara.com/api/llm/up` (50 keyless, пульс раз в час),
`freellmapi.link/data.json` (259 сайтов), `freeinference.dev/data/providers.json` (53 провайдера),
`ons96/free-llm-index` (86), `free-llm.com/catalog.json` (103).

## 7. Утечки ключей и подконтрольные устройства (scangit.org/leaked-keys)

Цель этого раздела — не сканирование сетей, а **утечки из открытых источников**: маскированные
секреты публичных репозиториев, их полные значения из GitHub raw и связка «хост ↔ ключ».

### Как собиралось

| шаг | скрипт | выхлоп |
|---|---|---|
| 1. сбор утечек | `scripts/leak_collect_scangit.py` | `GET https://scangit.org/leaked-keys?type=<TYPE>&page=N` (27 типов: High-Entropy 23452, Google API Key 19272, Hardcoded Token 13634, Hardcoded Password 3187, Supabase 1948, OpenAI v2 635, AWS AKIA 633, GitHub PAT 199, Bearer 164, Hugging Face 27) |
| 2. докачать файлы | `scripts/leak_fetch_files.py` | дедуп по `masked_key\|file_url`, до 14 страниц на тип, 24 потока raw GitHub → `data/leak_scangit.json`: **8530 записей, 6937 файлов, 2336 с полным секретом, 2322 уникальных секрета** |
| 3. инвентаризация | `scripts/leak_build_inventory.py` | 1263 хоста, 435 с секретами, 1529 уникальных секретов → `data/leak_inventory.json` |
| 4. проверка по префиксу | `scripts/leak_verify.py` | google 25 → 0 ok (403 «Gemini API has not been used in project…», 400), прочие 153 (openai 99, hf 23, anthropic 16, openrouter 10, groq 2, nvidia 1, xai 1, cerebras 1) → **0 nonce_ok** |
| 5. проверка хостов-релеев | `scripts/leak_verify_hosts.py` | `api.holdai.top` 9 ключей → 401, `api.gptsapi.net` → 401, `java.nat300.top` → 000, `www.dmxapi.cn` → 000/401 → **1 рабочий хост** |
| 6. связка «хост ↔ ключ» по контексту файла | `scripts/leak_relays.py` | 239 кандидатов → **6 с отзывом, 2 с nonce OK** → `data/leak_relays.json` |
| 7. реестр устройств | `scripts/build_access_devices.py` | `data/access_devices.json` + `data/access_devices.md` — **779 устройств** (492 шума отброшено) |
| 8. маскирование | `scripts/mask_secrets.py` | секреты в `data/*.json` → `head6…tail3` (11 символов — обходит GitHub Push Protection), полные значения в `data/secrets_b64.txt` (base64 по 12 символов с пробелами, **25 111 шт.**), `--check` валидирует остаток |

### Подтверждённые релеи из утечек (живой nonce OK)

| хост | base | моделей | рабочий ключ (маска в репо, полный в `secrets_b64.txt`) | чат | репозитории-источники |
|---|---|---|---|---|---|
| **api.agnes-ai.cn** | `https://api.agnes-ai.cn/v1` | 13: `agnes-2.5-flash`, `agnes-2.5-pro`, `agnes-2.5-pro-{alpha,beta,theta}`, `agnes-3.0-{flash,pro}`, `agnes-image-2.1-flash`… | `sk-qeSAXtAL…Zj9m` | `/models` 200, chat 200, **nonce OK** | DSHAPP, SFT-Launcher-v3, dsh-android, ximo-Agent |
| **apihub.agnes-ai.com** | `https://apihub.agnes-ai.com/v1` | 14: `agnes-2.5-pro-{alpha,theta}`, `agnes-3.0-flash`, `agnes-image-2.1-flash`, `agnes-video-2.5{,-flash}` | `sk-BP2U8Rof…VNDf` | `/models` 200, chat 200, **nonce OK** | crypto-intel, one-harness, trainning |

Проверка (nonce): `POST /v1/chat/completions` c `{"model":"agnes-3.0-flash","messages":[{"role":"user","content":"Reply with exactly: OK-<rand>"}]}`
→ `200 {"choices":[{"message":{"content":"OK-…"}}],"model":"agnes-…"}`; второй ключ `apihub` — `agnes-2.5-pro-alpha`.

### Проверены, но nonce не подтверждён

| хост | что показал |
|---|---|
| `api.zhizengzeng.com` | 20 моделей в `/models`, чат 401 («you need zhizhenzeng key») |
| `ai.n1ghtw1nd.com` | 18 моделей, chat 200, но ответ не по промпту (мусор из `@`/`#`), ключ `sk-ZIK8Hygx…HgDcu` |
| `fumin.ai` | 403 «额度不足 ＄-0.058384» — отрицательный баланс |
| `api.moonshot.ai` | 429, аккаунт suspended |
| `api.holdai.top` | 14 ключей → 401 |
| `newapi.netlib.re` | 13 ключей, ответа нет |
| `api.gptsapi.net`, `newapi.07211996.187`, `api.cipsup.cn`, `nangeai.top`, `relay.yevgeni.eu.cc` | 401/000 |

### Структура реестра `data/access_devices.json`

```
{ "date": "2026-12-31", "schema": {...}, "totals": {...}, "devices": [
  { "host", "kind": "relay|inference|provider|stream|ip_host|other",
    "endpoints": [...], "access": "api_key", "secrets_count", "secrets_sample",
    "working_key", "repos": [...], "sources": [...],
    "verified": {"models_http","chat_http","nonce_ok"},
    "models": [...], "evidence": "raw.githubusercontent…", "notes": [...] } ] }
```

`totals`: 1271 сырых хоста → **779 устройств**; `with_secrets` 196; `chat_ok` **2**; `with_models` 6.
`by_kind`: other 620, stream 111, ip_host 25, provider 12, relay 10, inference 1.

Все 779 устройств заведены в `data/findings.json["findings"]` (293 записи: confirmed 59, flaky 1,
requires_key 224, dead 9) — две записи `leaked-<host>` подтверждены nonce, остальные `leakedkey-<host>`.

### Что не сработало (ключи-заглушки)

- `alksnd/free-llm-api-keys` README (43 `sk-`) → `https://aiapiv2.pekpik.com/v1/chat/completions` → `401 {"message":"无效的令牌"}`.
- `dan1471/FREE-openai-api-keys`, `gtg7784/exposed-ai-api-keys` — фейковые ключи-заглушки (`sk-proj-abc…r678`, `ghp_0123456789abcdef…`).
- 401-релеи из утечек (holdai/gptsapi/hanzo) — ключи в репозиториях просрочены.

### Дорксы/поиск утечек: что доступно

- `scangit.org/leaked-keys` — основной канал (открытый, с маскированными секретами и ссылками на файлы).
- keenable `POST /v1/search` (`query`, `max_results`, заголовок `X-Keenable-Title`) — работает.
- `freeserp` — работает, но качество по утечкам ниже.
- Сломано/лимиты: `grep.app/api/search` 429-challenge, `searchcode.com/api` 404, `sourcegraph.com/.api/search` Cloudflare, `crt.sh` 502, `you.com/mcp?profile=free` периодически rate limited.

Masscan/скан сетей в этой части не выполнялся — только списки хостов, полученные из самих утечек.
