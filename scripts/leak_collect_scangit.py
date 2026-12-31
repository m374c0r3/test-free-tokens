#!/usr/bin/env python3
"""Сбор утечек из открытых источников: scangit.org/leaked-keys.

Для каждого типа секрета (OpenAI API Key v2, Google API Key, Hugging Face Token,
Bearer Token, ...) собираем таблицу лент: маскированный ключ, severity, репозиторий,
ссылку на файл в GitHub. Затем качаем строки исходников по raw.githubusercontent и
извлекаем ПОЛНЫЕ значения секретов (в UI они маскируются).

Выход: data/leak_scangit.json
Запуск: python3 scripts/leak_collect_scangit.py [--full]
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "leak_scangit.json")
UA = "curl/8"

MAX_PAGES = int(os.environ.get("SCANGIT_MAX_PAGES", "14"))
TYPES = [
    "OpenAI API Key v2", "OpenAI API Key", "Google API Key", "Hugging Face Token",
    "Bearer Token", "Hardcoded Token Assignment", "Hardcoded Password Assignment",
    "High-Entropy Secret (TruffleHog-style)", "GitHub Personal Access Token",
    "AWS Access Key ID", "Slack Webhook URL", "Telegram Bot Token",
]

SECRET_RE = re.compile(
    r"(sk-ant-[A-Za-z0-9_\-]{20,}|sk-proj-[A-Za-z0-9_\-]{20,}|sk-[A-Za-z0-9_\-]{20,}"
    r"|hf_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_\-]{30,}|nvapi-[A-Za-z0-9_\-]{20,}"
    r"|gsk_[A-Za-z0-9]{20,}|xai-[A-Za-z0-9_]{20,}|pplx-[A-Za-z0-9]{20,}"
    r"|github_pat_[A-Za-z0-9_]{20,}|ghp_[A-Za-z0-9]{20,}"
    r"|AKIA[0-9A-Z]{16}|csk-[a-z0-9]{20,})")


def curl(url, timeout=25):
    r = subprocess.run(["curl", "-sSL", "-m", str(timeout), "-H", f"User-Agent: {UA}", url],
                       capture_output=True, text=True, errors="replace")
    return r.stdout


def scrape_type(typ):
    rows = []
    seen = set()
    for page in range(1, MAX_PAGES + 1):
        q = urllib.parse.urlencode({"q": "", "type": typ, "page": page})
        html = curl(f"https://scangit.org/leaked-keys?{q}")
        if not html or "lk-table" not in html:
            break
        tr = re.findall(r"<tr>(.*?)</tr>", html, flags=re.S)
        found = 0  # строк на странице (до дедупа)
        for block in tr:
            m_key = re.search(r'class="lk-key">([^<]+)</code>', block)
            m_repo = re.search(r'/report/(\d+)"[^>]*>([^<]+)<', block)
            m_file = re.search(r'href="(https://github\.com/[^"]+)"', block)
            m_sev = re.search(r'class="lk-sev [a-z]+">([^<]+)<', block)
            if not (m_key and m_file):
                continue
            mk = m_key.group(1).strip() + "|" + m_file.group(1)
            if mk in seen:
                continue
            seen.add(mk)
            rows.append({
                "type": typ,
                "masked_key": m_key.group(1).strip(),
                "severity": (m_sev.group(1) if m_sev else "").strip(),
                "repo": (m_repo.group(2) if m_repo else "").strip(),
                "report_id": m_repo.group(1) if m_repo else "",
                "file_url": m_file.group(1).replace("/blob/HEAD/", "/blob/HEAD/"),
                "page": page,
            })
            found += 1
        if not tr:
            break
    return rows


def raw_from_github_url(url):
    """https://github.com/o/r/blob/HEAD/path#L12 -> https://raw.githubusercontent.com/o/r/HEAD/path"""
    u = url.split("#")[0]
    m = re.match(r"https://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.+)", u)
    if not m:
        return None
    org, repo, ref, path = m.groups()
    return f"https://raw.githubusercontent.com/{org}/{repo}/{ref}/{path}"


def main():
    full = "--full" in sys.argv
    data = {"date": "2026-12-31", "source": "scangit.org/leaked-keys",
            "note": "маскированные ключи из UI + полные значения из исходников GitHub",
            "types": {}, "rows": []}
    all_rows = []
    for typ in TYPES:
        rows = scrape_type(typ)
        data["types"][typ] = len(rows)
        all_rows += rows
        print(f"{typ:44s} rows={len(rows)}", flush=True)

    # уникальные файлы
    files = {}
    for r in all_rows:
        raw = raw_from_github_url(r["file_url"])
        if not raw:
            continue
        if raw not in files:
            files[raw] = curl(raw, timeout=20)
        src = files.get(raw) or ""
        line = 0
        mm = re.search(r"#L(\d+)", r["file_url"])
        context = ""
        if mm:
            ln = int(mm.group(1))
            ls = src.splitlines()
            context = "\n".join(ls[max(0, ln - 3):ln + 2])
        secs = sorted(set(SECRET_RE.findall(src)))
        r["secrets_in_file"] = secs[:20]
        r["context"] = context[:600]
        r["raw_url"] = raw
        if full:
            print(f"  {r['repo']} {r['masked_key']} -> {len(secs)} секретов", flush=True)

    data["rows"] = all_rows
    data["stats"] = {
        "rows": len(all_rows),
        "files_fetched": len(files),
        "with_full_secret": sum(1 for r in all_rows if r.get("secrets_in_file")),
        "unique_secrets": len({s for r in all_rows for s in r.get("secrets_in_file", [])}),
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print("\n", json.dumps(data["stats"], ensure_ascii=False))


if __name__ == "__main__":
    main()
