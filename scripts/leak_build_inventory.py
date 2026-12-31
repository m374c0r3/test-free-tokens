#!/usr/bin/env python3
"""Сборка реестра «устройств с доступом» из утечек (data/leak_scangit.json).

Выход: data/leak_inventory.json — список устройств (host) с полями:
  host, kind (self_hosted|api_provider), endpoints, access (key/token/anon),
  secrets [полные значения, красный), models (после проверки), verified, source, repo

Запуск: python3 scripts/leak_build_inventory.py
"""
import collections
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "leak_scangit.json")
OUT = os.path.join(ROOT, "data", "leak_inventory.json")

SECRET_RE = re.compile(
    r"(sk-ant-[A-Za-z0-9_\-]{20,}|sk-proj-[A-Za-z0-9_\-]{20,}|sk-or-v1-[A-Za-z0-9]{20,}"
    r"|sk-[A-Za-z0-9_\-]{20,}|hf_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_\-]{30,}"
    r"|nvapi-[A-Za-z0-9_\-]{20,}|gsk_[A-Za-z0-9]{20,}|xai-[A-Za-z0-9_]{20,}"
    r"|pplx-[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|ghp_[A-Za-z0-9]{20,}"
    r"|AKIA[0-9A-Z]{16}|csk-[a-z0-9]{20,})")

# префикс секрета -> провайдер / базовый URL для проверки
PROVIDERS = [
    ("sk-ant-", "anthropic", "https://api.anthropic.com/v1/messages", "anthropic"),
    ("sk-proj-", "openai", "https://api.openai.com/v1/chat/completions", "openai"),
    ("sk-or-v1-", "openrouter", "https://openrouter.ai/api/v1/chat/completions", "openai"),
    ("hf_", "huggingface", "https://router.huggingface.co/v1/chat/completions", "openai"),
    ("AIza", "google", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "openai"),
    ("nvapi-", "nvidia", "https://integrate.api.nvidia.com/v1/chat/completions", "openai"),
    ("gsk_", "groq", "https://api.groq.com/openai/v1/chat/completions", "openai"),
    ("xai-", "xai", "https://api.x.ai/v1/chat/completions", "openai"),
    ("pplx-", "perplexity", "https://api.perplexity.ai/chat/completions", "openai"),
    ("csk-", "cerebras", "https://api.cerebras.ai/v1/chat/completions", "openai"),
    ("sk-", "openai-compatible", None, "openai"),
]

URL_RE = re.compile(r"https?://[a-zA-Z0-9][a-zA-Z0-9.\-]*(?::\d+)?(?:/[A-Za-z0-9._\-]*)*")
FAKE_HINTS = ("example", "abcdef", "abcdefgh", "1234567890abcdef", "your_", "changeme",
              "placeholder", "xxxxxx", "akiaiosfodnn7example", "sk-xxx")


def provider_of(secret):
    for pref, name, url, wire in PROVIDERS:
        if secret.startswith(pref):
            return name, url, wire
    return None, None, None


def is_fake(s):
    sl = s.lower()
    return any(h in sl for h in FAKE_HINTS) or bool(re.search(r"(.)\1{5,}", s))


def host_of(url):
    return re.sub(r"^https?://", "", url).split("/")[0].split(":")[0].lower()


SKIP_HOSTS = {
    "github.com", "raw.githubusercontent.com", "lh3.googleusercontent.com", "amazon.com",
    "www.amazon.com", "images-na.ssl-images-amazon.com", "s3-alpha.figma.com", "imgur.com",
    "player.cuevana3.eu", "example.test", "example.com", "localhost", "127.0.0.1",
    "0.0.0.0", "schemas.microsoft.com", "w3.org", "fonts.googleapis.com", "cdn.jsdelivr.net",
    "npmjs.com", "unpkg.com", "bootstrapcdn.com", "googleapis.com",
}


def main():
    src = json.load(open(SRC, encoding="utf-8"))
    rows = src["rows"]
    devices = collections.defaultdict(lambda: {
        "host": "", "kind": "", "endpoints": set(), "access": set(), "secrets": set(),
        "repos": set(), "reports": set(), "models": [], "verified": None,
        "source": "scangit.org/leaked-keys", "example_file": "",
    })

    for r in rows:
        ctx = r.get("context", "") or ""
        secs = [s for s in (r.get("secrets_in_file") or []) if not is_fake(s)]
        urls = [u for u in URL_RE.findall(ctx) if host_of(u) not in SKIP_HOSTS]

        targets = []
        for u in urls:
            h = host_of(u)
            if h.startswith("127.") or h == "localhost":
                continue
            targets.append((u, h))
        # если в контексте нет URL — привязываем к провайдеру по префиксу ключа
        if not targets and secs:
            for s in secs:
                prov, base, wire = provider_of(s)
                if base:
                    targets.append((base, host_of(base)))
                    break

        seen_hosts = set()
        for u, h in targets:
            if h in seen_hosts:
                continue
            seen_hosts.add(h)
            d = devices[h]
            d["host"] = h
            d["endpoints"].add(u)
            d["repos"].add(r.get("repo", ""))
            d["reports"].add(r.get("report_id", ""))
            if not d["example_file"]:
                d["example_file"] = r.get("raw_url") or r.get("file_url", "")
            d["kind"] = "self_hosted" if (re.match(r"^\d+\.\d+\.\d+\.\d+$", h)
                                          or h.endswith(".local") or ":" in u) else "api_provider"
            for s in secs:
                d["secrets"].add(s)
                d["access"].add("api_key")
            if not secs:
                d["access"].add("unknown")

    out = []
    for h, d in sorted(devices.items(), key=lambda kv: -len(kv[1]["secrets"])):
        out.append({
            "host": d["host"], "kind": d["kind"],
            "endpoints": sorted(d["endpoints"]),
            "access": sorted(d["access"]),
            "secrets": sorted(d["secrets"]),
            "repos": sorted(x for x in d["repos"] if x),
            "reports": sorted(x for x in d["reports"] if x),
            "models": d["models"], "verified": d["verified"],
            "source": d["source"], "example_file": d["example_file"],
        })

    payload = {
        "date": "2026-12-31",
        "note": "реестр устройств с доступом из утечек (scangit.org/leaked-keys -> GitHub raw). "
                "secrets — полные значения из исходников; host/endpoint — куда они относятся по контексту.",
        "devices": out,
        "stats": {
            "devices": len(out),
            "self_hosted": sum(1 for d in out if d["kind"] == "self_hosted"),
            "api_providers": sum(1 for d in out if d["kind"] == "api_provider"),
            "with_secrets": sum(1 for d in out if d["secrets"]),
            "unique_secrets": len({s for d in out for s in d["secrets"]}),
        },
        "filters": {"skipped_hosts": sorted(SKIP_HOSTS), "fake_hints": list(FAKE_HINTS)},
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=1, ensure_ascii=False)
    print(json.dumps(payload["stats"], ensure_ascii=False))
    for d in out[:20]:
        print(f"  {d['host']:40s} {d['kind']:12s} secrets={len(d['secrets'])} repos={len(d['repos'])}")


if __name__ == "__main__":
    main()
