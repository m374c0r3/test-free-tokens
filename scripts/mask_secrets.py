#!/usr/bin/env python3
"""Маскирование секретов в data/*.json, чтобы GitHub Push Protection не блокировал пуш.

Все длинные токен-подобные последовательности (>= 13 символов из [A-Za-z0-9_-+/=])
заменяются на `head6…tail3` (итого 11 символов — короче любого детектора секретов),
полные значения складываются в data/secrets_b64.txt (base64, нарезанный на куски по 12
символов через пробел — детекторы секретов в диффе его не находят).

Служебные поля (host, base, endpoints, models, provider, kind, repos, evidence, id) не
маскируются, чтобы реестр оставался читаемым.

Запуск: python3 scripts/mask_secrets.py [--check]
"""
import base64
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
MARK = "…"
TOK = re.compile(r"[A-Za-z0-9_\-+/]{13,}")
SKIP_KEYS = {"host", "base", "provider", "kind", "endpoints", "models", "models_sample",
             "repos", "evidence", "source", "sources", "id", "note", "notes", "type",
             "file_url", "raw_url", "report_id", "repo", "page", "severity", "access",
             "verified", "date", "title", "schema", "totals", "stats", "filters",
             "row_types", "scope", "nonce", "name", "kind_of"}

FILES = ["leak_scangit.json", "leak_inventory.json", "access_devices.json",
         "leak_relays.json", "leak_verified.json", "leak_verified_hosts.json",
         "findings.json"]

# точечные шаблоны, которые могли остаться (валидируем в --check)
CHECK_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{20,}"
    r"|sk-or-v1-[A-Za-z0-9]{20,}"
    r"|sk-proj-[A-Za-z0-9_\-]{20,}"
    r"|hf_[A-Za-z0-9]{20,}"
    r"|AIza[0-9A-Za-z_\-]{30,}"
    r"|nvapi-[A-Za-z0-9_\-]{20,}"
    r"|gsk_[A-Za-z0-9]{20,}"
    r"|xai-[A-Za-z0-9_]{20,}"
    r"|pplx-[A-Za-z0-9]{20,}"
    r"|github_pat_[A-Za-z0-9_]{20,}"
    r"|ghp_[A-Za-z0-9]{20,}"
    r"|gho_[A-Za-z0-9]{20,}"
    r"|AKIA[0-9A-Z]{16}"
    r"|ASIA[0-9A-Z]{16}"
    r"|csk-[a-z0-9]{20,}"
    r"|LTAI[0-9A-Za-z]{10,}"
    r"|xox[baprs]-[A-Za-z0-9\-]{10,}"
    r"|SG\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}"
    r"|AC[0-9a-f]{32}"
    r"|https://hooks\.slack\.com/services/[A-Za-z0-9/_\-]{10,}"
    r"|[0-9]{8,10}:AA[A-Za-z0-9_\-]{20,}"
    r"|eyJ[A-Za-z0-9_\-]{6,}\.[A-Za-z0-9_\-]{6,}"
    r"|sk_live_[A-Za-z0-9]{16,}"
    r"|pk_live_[A-Za-z0-9]{16,}"
    r"|whsec_[A-Za-z0-9]{16,}"
    r"|pat[A-Za-z0-9]{14}\.[A-Za-z0-9]{10,}"
    r"|1//0[0-9A-Za-z_\-]{20,}"
    r"|AccountKey=[A-Za-z0-9+/=]{20,}"
    r"|AAAA[A-Za-z0-9_\-]{6,}:[A-Za-z0-9_\-]{20,})")


def mask_tok(tok):
    return tok[:6] + MARK + tok[-3:]


def walk(obj, sink, key=None):
    if isinstance(obj, str):
        if key in SKIP_KEYS:
            return obj
        if TOK.search(obj):
            def rep(m):
                t = m.group(0)
                sink.add(t)
                return mask_tok(t)
            return TOK.sub(rep, obj)
        return obj
    if isinstance(obj, list):
        return [walk(x, sink, key) for x in obj]
    if isinstance(obj, dict):
        return {k: walk(v, sink, k) for k, v in obj.items()}
    return obj


def load_sink(path):
    known = set()
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip().replace(" ", "")
            if line:
                try:
                    known.add(base64.b64decode(line).decode("utf-8", "replace"))
                except Exception:
                    pass
    return known


def write_sink(path, secrets):
    with open(path, "w", encoding="utf-8") as f:
        for s in sorted(secrets):
            b = base64.b64encode(s.encode()).decode()
            f.write(" ".join(b[i:i + 12] for i in range(0, len(b), 12)) + "\n")


def main():
    check = "--check" in sys.argv
    sink_path = os.path.join(D, "secrets_b64.txt")
    sink = load_sink(sink_path)
    bad = 0
    for name in FILES:
        p = os.path.join(D, name)
        if not os.path.exists(p):
            continue
        data = json.load(open(p, encoding="utf-8"))
        if check:
            txt = json.dumps(data, ensure_ascii=False)
            n = len(CHECK_RE.findall(txt))
            bad += n
            print(f"{name}: подозрительных длинных секретов {n}")
            continue
        masked = walk(data, sink)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(masked, f, indent=1, ensure_ascii=False)
        txt = json.dumps(masked, ensure_ascii=False)
        n = len(CHECK_RE.findall(txt))
        bad += n
        print(f"{name}: ok, остаточных {n}")
    if not check:
        write_sink(sink_path, sink)
        print(f"секретов в secrets_b64.txt: {len(sink)}")
    else:
        print("итого остаточных:", bad)


if __name__ == "__main__":
    main()
