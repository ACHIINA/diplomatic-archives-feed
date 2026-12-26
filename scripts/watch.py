"""Collect public release notices. A meeting date never becomes a release date."""
from __future__ import annotations

import concurrent.futures
import json
import re
import subprocess
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from app.adapters import decode_body, parse_english_date, strip_tags

ROOT = Path(__file__).resolve().parents[1]
JST = timezone(timedelta(hours=9))
URLS = {
    "US": "https://www.archives.gov/foia/pra-notifications",
    "JP": "https://www.mofa.go.jp/mofaj/public/suishiniinkai.html",
    "CH": "https://www.dodis.ch/de",
    "AU": "https://www.naa.gov.au/about-us/media/annual-cabinet-records",
    "GB": "https://www.nationalarchives.gov.uk/news/document-releases/",
    "DE": "https://www.ifz-muenchen.de/aapd",
    "KR": "https://diplomaticarchives.mofa.go.kr/new/board/notice.jsp",
}
LIMIT = 12 * 1024 * 1024


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "DiplomaticArchivesFeed/1.0 (+https://github.com/ACHIINA/diplomatic-archives-feed)"})
    with urllib.request.urlopen(request, timeout=18) as resp:
        raw = resp.read(LIMIT + 1)
        if len(raw) > LIMIT or urlsplit(resp.url).hostname != urlsplit(url).hostname:
            raise ValueError("Unexpected response")
        return raw


def anchors(page, base):
    for href, label in re.findall(r"""<a\b[^>]*?\bhref=["']([^"']+)["'][^>]*>(.*?)</a>""", page, re.I | re.S):
        url = urljoin(base, href)
        parsed = urlsplit(url)
        if parsed.scheme == "https" and parsed.netloc == urlsplit(base).netloc:
            yield url, strip_tags(label)


def release_day(text, number):
    text = " ".join(text.split())
    if not re.search(r"\bPA\s+" + re.escape(number) + r"\b", text[:500]):
        return None
    matches = re.findall(r"60 working days from the date of this letter,? which is ([A-Za-z]+ \d{1,2},? \d{4})", text, re.I)
    days = {parse_english_date(s) for s in matches}
    if len(days) != 1 or None in days:
        return None
    return date.fromisoformat(days.pop()).isoformat()


def pdf_day(url, number):
    raw = fetch(url)
    if not raw.startswith(b"%PDF-"):
        raise ValueError("Not PDF")
    result = subprocess.run(["pdftotext", "-f", "1", "-l", "2", "-", "-"],
                            input=raw, capture_output=True, timeout=15, check=True)
    return release_day(result.stdout.decode("utf-8", "replace"), number)


def item(key, country, url, ja, en, day=None, kind="check", **extra):
    return {"origin_id": key, "source_country": country, "url": url, "title_ja": ja,
            "title_orig": en, "event_date": day, "kind": kind, **extra}


def nara(page, old, today):
    count = attempts = 0
    for url, label in anchors(page, URLS["US"]):
        match = re.search(r"PA\s+(\d{4}-\d{3})\s*\((.+?)\)", label)
        if not match or not url.lower().endswith(".pdf") or not urlsplit(url).path.startswith("/files/"):
            continue
        number, subject = match.groups()
        # The most recent older notices were checked at the initial import.
        if number < "2026-119" or number == "2026-123":  # 123 was due on 21 December 2026
            continue
        count += 1
        if count > 40:
            break
        key = "pa:" + number
        if old.get(key, {}).get("event_date") and old[key]["url"] == url:
            continue
        if attempts >= 20:
            raise ValueError("Batch limit")
        attempts += 1
        try:
            day = pdf_day(url, number)
        except (ValueError, OSError, subprocess.SubprocessError):
            day = None
        if day and day < "2026-12-26":
            continue
        old[key] = item(key, "US", url, f"米国立公文書館 PA {number}（{subject}）",
                        f"PA {number} · {subject}", day, "notice" if day else "check")
    if count == 0:
        raise ValueError("No PRA letters")


def japan(page, old, today):
    matches = 0
    for url, label in anchors(page, URLS["JP"]):
        m = re.search(r"第\s*(\d+)\s*回会合", label)
        if not m:
            continue
        matches += 1
        number = int(m[1])
        if number <= 41:
            continue
        key = f"mofa:{number}"
        old[key] = item(key, "JP", url, f"外交記録公開推進委員会 第{number}回会合",
                        f"Diplomatic records disclosure committee · Meeting {number}", kind="review")
    if not matches:
        raise ValueError("No meetings")


def switzerland(page, old, today):
    if "Dodis" not in page:
        raise ValueError("Missing Dodis page")
    for url, label in anchors(page, URLS["CH"]):
        m = re.search(r"/vernissage(\d{4})/?$", url)
        if not m:
            continue
        year = m[1]
        key = f"ch-dodis:dds-{year}-planned"
        if old.get(key, {}).get("event_date"):
            continue
        body = strip_tags(decode_body(fetch(url)))
        # The launch event is often several days after publication.
        found = re.search(r"am (\d{1,2})\. Januar (20\d\d) veröffentlichen wird", body)
        day = date(int(found[2]), 1, int(found[1])).isoformat() if found else None
        old[key] = item(key, "CH", url, f"スイス外交文書集 DDS {year}年版", f"Swiss diplomatic documents · DDS {year}",
                        day, "notice" if day else "check")


def annual(country, page, old, today):
    url = URLS[country]
    text = strip_tags(page)
    if country == "AU":
        if not re.search("1 January each year.{0,100}Cabinet records", text, re.I):
            raise ValueError("Annual rule unconfirmed")
        target = today.year + 1
        year = target - 21
        key = f"au-naa:cabinet-{year}-planned"
        old[key] = item(key, country, url, f"豪州 {year}年閣議文書（年次公開の見込み）",
                        f"Australian Cabinet records for {year} (annual estimate)", f"{target}-01-01", "estimate")
    elif country == "DE":
        if "Auswärtigen Politik" not in text and "AAPD" not in text:
            raise ValueError("Missing AAPD page")
        for snippet in re.split(r"[.!?] ", text):
            m = re.search(r"(?:Jahrgang|Jahresband|Band|AAPD)\s+(\d{4})", snippet)
            if m and re.search(r"erscheint|erscheinen wird|voraussichtlich", snippet, re.I):
                year = m[1]
                old["aapd:"+year] = item("aapd:"+year, country, url, f"ドイツ外交文書集 AAPD {year}年版", f"AAPD {year}")
    elif country == "KR":
        if "공지사항" not in text:
            raise ValueError("Missing notice board")
        for num, title in re.findall(r"viewpage\('(\d+)'\).*?>([^<]+)</a>", page):
            title = strip_tags(title)
            if re.search(r"외교문서\s*(?:공개|특별공개)|공개\s*예정", title):
                key = f"kr:{num}"
                old[key] = item(key, country, url, "韓国外交史料館 · "+title, "Korean diplomatic archives · "+title)
    elif country == "GB":
        if not re.search("document releases", text, re.I):
            raise ValueError("Missing UK release list")
        for href, title in anchors(page, url):
            if href.startswith(url) and re.search(r"forthcoming|to be released|will (?:open|release)|upcoming|due for release", title, re.I):
                key = "gb:" + urlsplit(href).path.rstrip("/").split("/")[-1]
                old[key] = item(key, country, href, "英国国立公文書館 · "+title, title)


def check(country, previous, today):
    old = {r["origin_id"]: r for r in previous["items"] if r["source_country"] == country}
    stats = dict(previous.get("sources", {}).get(country, {}))
    stats["url"] = URLS[country]
    try:
        page = decode_body(fetch(URLS[country]))
        if country in ("US", "JP", "CH"):
            {"US": nara, "JP": japan, "CH": switzerland}[country](page, old, today)
        else:
            annual(country, page, old, today)
        stats.update(status="ok", success=today.isoformat())
        if country == "US" and any(r["kind"] == "check" for r in old.values()):
            stats["status"] = "partial"
    except Exception as exc:
        print(country, type(exc).__name__, getattr(exc, "code", ""), file=sys.stderr)
        stats["status"] = "error"
    return country, stats, list(old.values())


def run(previous):
    today = datetime.now(JST).date()
    report = {"checked": today.isoformat(), "sources": {}, "items": []}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for country, stats, items in pool.map(lambda c: check(c, previous, today), URLS):
            report["sources"][country] = stats
            report["items"].extend(items)
    return report


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    initial = json.loads((ROOT/"static/notices.json").read_text())
    if dest.is_file():
        initial = json.loads(dest.read_text())
    result = run(initial)
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(result["checked"], {k:v["status"] for k,v in result["sources"].items()}, len(result["items"]))
