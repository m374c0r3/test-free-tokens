#!/usr/bin/env python3
"""Волна утечек, шаг 2: дампим ВСЕ страницы scangit.org/leaked-keys по типам секретов,
дедуплицируем по (masked_key,file_url), затем скачиваем исходники с GitHub raw и
извлекаем полные значения секретов.

Отличия от leak_collect_scangit.py: страницы нумеруются с 1 (page=0 == page=1),
дедуп глобальный, длина прогона настраивается SCANGIT_MAX_PAGES.

Выход: data/leak_scangit.json
"""
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "leak_scangit.json")
MAX_PAGES = int(os.environ.get("SCANGIT_MAX_PAGES", "14"))
UA = "curl/8"

TYPES = [
    "OpenAI API Key v2", "OpenAI API Key", "Google API Key", "Hugging Face Token",
    "Bearer Token", "Hardcoded Token Assignment", "Hardcoded Password Assignment",
    "High-Entropy Secret (TruffleHog-style)", "GitHub Personal Access Token",
    "AWS Access Key ID", "Slack Webhook URL", "Telegram Bot Token",
    "Supabase Key", "JSON Web Token", "Basic Auth Header", "AWS Secret Access Key",
    "Azure Storage Key", "Redis Connection String", "Discord Bot Token",
    "Replicate API Token", "SendGrid API Key", "Alibaba Access Key",
    "Artifactory API Token", "Mapbox Token", "Yandex API Key", "OAuth Client Secret",
]

SECRET_RE = re.compile(
    r"(sk-ant-[A-Za-z0-9_\-]{20,}|sk-proj-[A-Za-z0-9_\-]{20,}|sk-or-v1-[A-Za-z0-9]{20,}"
    r"|sk-[A-Za-z0-9_\-]{20,}|hf_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_\-]{30,}"
    r"|nvapi-[A-Za-z0-9_\-]{20,}|gsk_[A-Za-z0-9]{20,}|xai-[A-Za-z0-9_]{20,}"
    r"|pplx-[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|ghp_[A-Za-z0-9]{20,}"
    r"|AKIA[0-9A-Z]{16}|csk-[a-z0-9]{20,})")


def curl(url, timeout=25):
    r = subprocess.run(["curl", "-sSL", "-m", str(timeout), "-H", f"User-Agent: {UA}", url],
                       capture_output=True, text=True, errors="replace")
    return r.stdout


def scrape_type(typ):
    rows, seen = [], set()
    for page in range(1, MAX_PAGES + 1):
        q = urllib.parse.urlencode({"q": "", "type": typ, "page": page})
        html = curl(f"https://scangit.org/leaked-keys?{q}")
        if not html or "lk-table" not in html:
            break
        tr = re.findall(r"<tr>(.*?)</tr>", html, flags=re.S)
        if not tr:
            break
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
                "type": typ, "masked_key": m_key.group(1).strip(),
                "severity": (m_sev.group(1) if m_sev else "").strip(),
                "repo": (m_repo.group(2) if m_repo else "").strip(),
                "report_id": m_repo.group(1) if m_repo else "",
                "file_url": m_file.group(1), "page": page,
            })
    return rows


def raw_from_github_url(url):
    m = re.match(r"https://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.+)", url.split("#")[0])
    if not m:
        return None
    org, repo, ref, path = m.groups()
    return f"https://raw.githubusercontent.com/{org}/{repo}/{ref}/{path}"


def main():
    all_rows = []
    stats_types = {}
    for typ in TYPES:
        rows = scrape_type(typ)
        stats_types[typ] = len(rows)
        all_rows += rows
        print(f"{typ:44s} rows={len(rows)}", flush=True)

    files = {}
    raws = {}
    for r in all_rows:
        raw = raw_from_github_url(r["file_url"])
        if raw:
            raws[r["file_url"]] = raw
            files.setdefault(raw, None)
    print(f"уникальных файлов к скачиванию: {len(files)}", flush=True)
    with cf.ThreadPoolExecutor(24) as ex:
        for raw, body in zip(list(files), ex.map(lambda u: curl(u, timeout=20), list(files))):
            files[raw] = body

    for r in all_rows:
        raw = raws.get(r["file_url"])
        src = files.get(raw) or "" if raw else ""
        secs = sorted(set(SECRET_RE.findall(src)))
        r["secrets_in_file"] = secs[:30]
        mm = re.search(r"#L(\d+)", r["file_url"])
        if mm and src:
            ln = int(mm.group(1))
            ls = src.splitlines()
            r["context"] = "\n".join(ls[max(0, ln - 3):ln + 2])[:600]
        else:
            r["context"] = ""
        if raw:
            r["raw_url"] = raw

    payload = {"date": "2026-12-31", "source": "scangit.org/leaked-keys",
               "note": "маскированные ключи из UI + полные значения из исходников GitHub",
               "types": stats_types, "rows": all_rows,
               "stats": {"rows": len(all_rows), "files_fetched": len(files),
                         "with_full_secret": sum(1 for r in all_rows if r.get("secrets_in_file")),
                         "unique_secrets": len({s for r in all_rows for s in r.get("secrets_in_file", [])})}}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=1, ensure_ascii=False)
    print(json.dumps(payload["stats"], ensure_ascii=False))


if __name__ == "__main__":
    main()
