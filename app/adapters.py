"""Source adapters for US, UK, and JP diplomatic archives.

Each adapter separates fetch / parse / normalize so adding new institutions
never duplicates core DB, diffing, or UI logic.
"""
from __future__ import annotations

import hashlib
import html
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import Any, Callable
from urllib.parse import urljoin

USER_AGENT = "DiplomaticArchivesFeedMVP/0.1 (research prototype; low-rate; contact: local)"
REQUEST_TIMEOUT = 20

MONTHS = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}


class FetchError(RuntimeError):
    def __init__(self, message: str, http_status: int | None = None):
        super().__init__(message)
        self.http_status = http_status


@dataclass(frozen=True)
class SourceSpec:
    meta: dict[str, Any]
    parser: Callable[[bytes, str], list[dict[str, Any]]]
    encoding: str = "utf-8"
    auto_fetch: bool = True
    manual_reason: str = ""


def strip_tags(raw_html: str) -> str:
    text = re.sub(r"<script[\s\S]*?</script>", " ", raw_html, flags=re.I)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def parse_english_date(text: str) -> str | None:
    m = re.search(
        r"\b(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})\b",
        text,
        re.I,
    )
    if m:
        day, mon, year = int(m.group(1)), MONTHS[m.group(2).lower()], int(m.group(3))
        return f"{year:04d}-{mon:02d}-{day:02d}"
    m = re.search(
        r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),?\s+(\d{4})\b",
        text,
        re.I,
    )
    if m:
        mon, day, year = MONTHS[m.group(1).lower()], int(m.group(2)), int(m.group(3))
        return f"{year:04d}-{mon:02d}-{day:02d}"
    m = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", text)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    return None


def parse_japanese_date(text: str) -> str | None:
    m = re.search(r"(\d{4})[/年.\-](\d{1,2})[/月.\-](\d{1,2})", text)
    if m:
        return f"{int(m.group(1)):04d}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    return None


def safe_url(base_url: str, href: str) -> str | None:
    href = html.unescape(href.strip())
    if not href or href.startswith(("javascript:", "mailto:", "#")):
        return None
    full = urljoin(base_url, href)
    if not full.startswith(("http://", "https://")):
        return None
    return full


def fetch_bytes(url: str) -> tuple[int, bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
            status = getattr(resp, "status", 200)
            body = resp.read()
            ctype = resp.headers.get("Content-Type", "")
            return status, body, ctype
    except urllib.error.HTTPError as e:
        raise FetchError(f"HTTP {e.code}: {e.reason}", http_status=e.code) from e
    except Exception as e:
        raise FetchError(f"{type(e).__name__}: {e}") from e


def decode_body(raw: bytes, default_encoding: str = "utf-8") -> str:
    m = re.search(br"charset=[\"\']?([a-zA-Z0-9_-]+)", raw[:3000], re.I)
    if m:
        enc = m.group(1).decode("ascii", errors="ignore").lower()
        if enc in ("shift_jis", "sjis", "x-sjis"):
            enc = "cp932"
        try:
            return raw.decode(enc, errors="replace")
        except LookupError:
            pass
    try:
        return raw.decode(default_encoding, errors="replace")
    except LookupError:
        return raw.decode("utf-8", errors="replace")


# --- Parsers ---

def parse_us_nsa(raw: bytes, base_url: str) -> list[dict[str, Any]]:
    text = decode_body(raw, "utf-8")
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    # Extract briefing-book links from NSA home (lightweight, 68KB)
    for m in re.finditer(
        r'<a[^>]+href="([^"]*briefing-book/[^"#?]+)"[^>]*>([\s\S]{0,600}?)</a>',
        text,
        re.I,
    ):
        url = safe_url(base_url, m.group(1))
        if not url or url in seen:
            continue
        title = strip_tags(m.group(2))
        if len(title) < 6:
            # fallback: derive readable title from slug
            slug = url.rstrip("/").split("/")[-1]
            title = slug.replace("-", " ").title()
        # Filter out pure nav/image duplicates
        if title.lower() in ("read more", "briefing book", "more"):
            continue
        seen.add(url)
        date_m = re.search(r"/briefing-book/(?:[^/]+/)?(\d{4}-\d{2}-\d{2})/", url)
        event_date = date_m.group(1) if date_m else None
        slug_part = "/".join(url.split("/briefing-book/")[1:]).strip("/")
        origin_id = f"nsa:{slug_part}"
        items.append({
            "source_id": "us-nsa",
            "source_country": "US",
            "origin_id": origin_id,
            "title_orig": title[:240],
            "title_ja": "",
            "summary_ja": "",
            "url": url,
            "subject_countries": _guess_countries_en(title + " " + url),
            "topics": ["機密解除", "Briefing Book"],
            "record_date": None,
            "record_date_precision": "unknown",
            "release_kind": "編集史料集公刊",
            "access_status": "全文オンライン",
            "event_date": event_date,
            "event_date_precision": "day" if event_date else "unknown",
            "event_note": "NSAトップ掲載のBriefing Book（既出史料を含む可能性あり）",
        })
        if len(items) >= 20:
            break
    return items


def parse_us_frus_atom(raw: bytes, base_url: str) -> list[dict[str, Any]]:
    text = decode_body(raw, "utf-8")
    root = ET.fromstring(text)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    items: list[dict[str, Any]] = []
    for entry in root.findall("a:entry", ns):
        entry_id = (entry.findtext("a:id", "", ns) or "").strip()
        title = (entry.findtext("a:title", "", ns) or "").strip()
        link_el = entry.find("a:link", ns)
        href = link_el.attrib.get("href", "") if link_el is not None else entry_id
        url = safe_url(base_url, href)
        if not url or not entry_id:
            continue
        published = (entry.findtext("a:published", "", ns) or "").strip()
        updated = (entry.findtext("a:updated", "", ns) or "").strip()
        event_date = parse_english_date(published) or parse_english_date(updated)
        vol_slug = entry_id.rstrip("/").split("/")[-1]
        if not title:
            title = f"Foreign Relations of the United States: {vol_slug.upper()}"
        year_match = re.search(r"frus(\d{4}(?:-\d{2,4})?)", vol_slug, re.I)
        record_date = year_match.group(1) if year_match else None
        items.append({
            "source_id": "us-frus",
            "source_country": "US",
            "origin_id": f"frus:{vol_slug}",
            "title_orig": title,
            "title_ja": "",
            "summary_ja": "",
            "url": url,
            "subject_countries": ["US"],
            "topics": ["FRUS", "外交文書集"],
            "record_date": record_date,
            "record_date_precision": "range" if record_date else "unknown",
            "release_kind": "編集史料集公刊",
            "access_status": "全文オンライン",
            "event_date": event_date,
            "event_date_precision": "day" if event_date else "unknown",
            "event_note": "FRUS公式Atomフィード（最新10巻）",
        })
    return items


def parse_us_ndc(raw: bytes, base_url: str) -> list[dict[str, Any]]:
    text = decode_body(raw, "utf-8")
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for m in re.finditer(r'<a[^>]+href="([^"]+\.(?:pdf|xlsx?|csv))"[^>]*>([\s\S]{0,200}?)</a>', text, re.I):
        url = safe_url(base_url, m.group(1))
        if not url or url in seen:
            continue
        title = strip_tags(m.group(2))
        if not title or len(title) < 4:
            continue
        seen.add(url)
        fy_m = re.search(r"(FY\s*\d{4}[-_\s]?Q\d|20\d{2}[-_\s]?Q\d)", title + " " + url, re.I)
        origin_id = f"ndc:{url.rstrip('/').split('/')[-1]}"
        items.append({
            "source_id": "us-ndc",
            "source_country": "US",
            "origin_id": origin_id,
            "title_orig": title[:240],
            "title_ja": "",
            "summary_ja": "",
            "url": url,
            "subject_countries": ["US"],
            "topics": ["NDC", "機密解除リスト"],
            "record_date": fy_m.group(1).upper() if fy_m else None,
            "record_date_precision": "quarter" if fy_m else "unknown",
            "release_kind": "原本閲覧公開",
            "access_status": "目録公開（全文有無は個別確認）",
            "event_date": None,
            "event_date_precision": "unknown",
            "event_note": "NDC公開リスト（Excel/PDF）リンク",
        })
        if len(items) >= 15:
            break
    return items


def parse_gb_tna(raw: bytes, base_url: str) -> list[dict[str, Any]]:
    text = decode_body(raw, "utf-8")
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    # Grab article blocks or h2/h3 links inside document-releases
    for m in re.finditer(
        r'<h[23][^>]*>\s*<a[^>]+href="([^"]*/news/document-releases/[^"]+)"[^>]*>([\s\S]{0,300}?)</a>\s*</h[23]>([\s\S]{0,500})',
        text,
        re.I,
    ):
        url = safe_url(base_url, m.group(1))
        if not url or url in seen or url.rstrip("/") == base_url.rstrip("/"):
            continue
        title = strip_tags(m.group(2))
        if len(title) < 5:
            continue
        seen.add(url)
        tail = strip_tags(m.group(3))
        event_date = parse_english_date(tail) or parse_english_date(title)
        slug = url.rstrip("/").split("/")[-1]
        items.append({
            "source_id": "gb-tna",
            "source_country": "GB",
            "origin_id": f"tna-news:{slug}",
            "title_orig": title[:240],
            "title_ja": "",
            "summary_ja": "",
            "url": url,
            "subject_countries": _guess_countries_en(title + " " + tail),
            "topics": ["英国公文書", "TNA新着"],
            "record_date": None,
            "record_date_precision": "unknown",
            "release_kind": "原本閲覧公開",
            "access_status": "館内閲覧中心（デジタル有無は個別確認）",
            "event_date": event_date,
            "event_date_precision": "day" if event_date else "unknown",
            "event_note": "TNA Document releases公式告知",
        })
    return items


def parse_gb_dbpo(raw: bytes, base_url: str) -> list[dict[str, Any]]:
    text = decode_body(raw, "utf-8")
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for m in re.finditer(
        r'<a[^>]+href="([^"]+)"[^>]*>([\s\S]{0,200}?)</a>',
        text,
        re.I,
    ):
        url = safe_url(base_url, m.group(1))
        if not url or url in seen or url.rstrip("/") == base_url.rstrip("/"):
            continue
        title = strip_tags(m.group(2))
        hay = (title + " " + url).lower()
        if len(title) < 8:
            continue
        if not (
            "assets.publishing.service.gov.uk" in url
            or "british-diplomats-directory" in hay
            or "documents-on-british-policy" in hay
            or "dbpo" in hay
            or ("historian" in hay and "publication" in hay)
        ):
            continue
        seen.add(url)
        slug = hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]
        items.append({
            "source_id": "gb-dbpo",
            "source_country": "GB",
            "origin_id": f"fcdo:{slug}",
            "title_orig": title[:240],
            "title_ja": "",
            "summary_ja": "",
            "url": url,
            "subject_countries": ["GB"],
            "topics": ["DBPO", "英国外交文書"],
            "record_date": None,
            "record_date_precision": "unknown",
            "release_kind": "編集史料集公刊",
            "access_status": "公開データセット／一部購読制限あり",
            "event_date": None,
            "event_date_precision": "unknown",
            "event_note": "FCDO Historiansオンライン出版物（GOV.UK）",
        })
        if len(items) >= 12:
            break
    return items


def parse_jp_jacar(raw: bytes, base_url: str) -> list[dict[str, Any]]:
    text = decode_body(raw, "utf-8")
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for m in re.finditer(
        r'<li[^>]*>\s*(?:<time[^>]*>([\s\S]*?)</time>)?\s*<a[^>]+href="([^"]+)"[^>]*>([\s\S]{0,300}?)</a>\s*</li>',
        text,
        re.I,
    ):
        date_txt = strip_tags(m.group(1) or "")
        url = safe_url(base_url, m.group(2))
        title = strip_tags(m.group(3))
        if not url or url in seen or len(title) < 4:
            continue
        seen.add(url)
        event_date = parse_japanese_date(date_txt) or parse_japanese_date(title)
        slug = url.rstrip("/").split("/")[-1]
        kind = "新規電子化" if ("公開" in title and ("資料" in title or "画像" in title)) else "既刊更新"
        items.append({
            "source_id": "jp-jacar",
            "source_country": "JP",
            "origin_id": f"jacar-news:{slug}",
            "title_orig": title[:240],
            "title_ja": title[:240],
            "summary_ja": "",
            "url": url,
            "subject_countries": _guess_countries_ja(title),
            "topics": ["JACAR", "デジタル公開"],
            "record_date": None,
            "record_date_precision": "unknown",
            "release_kind": kind,
            "access_status": "全文オンライン（対象資料による）",
            "event_date": event_date,
            "event_date_precision": "day" if event_date else "unknown",
            "event_note": "JACAR新着情報フィード（/wp/janews/）",
        })
        if len(items) >= 15:
            break
    return items


def parse_jp_naj(raw: bytes, base_url: str) -> list[dict[str, Any]]:
    text = decode_body(raw, "cp932")
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>([\s\S]{0,200}?)</a>', text, re.I):
        url = safe_url(base_url, m.group(1))
        title = strip_tags(m.group(2))
        if not url or url in seen or len(title) < 6:
            continue
        if not any(k in title for k in ("デジタル", "公開", "追加", "令和", "202")):
            continue
        if "digital.archives.go.jp" not in url and "/owning/" not in url and "naj_news" not in url:
            continue
        seen.add(url)
        event_date = parse_japanese_date(title)
        origin_id = f"naj:{hashlib.sha256(url.encode('utf-8')).hexdigest()[:12]}"
        items.append({
            "source_id": "jp-naj",
            "source_country": "JP",
            "origin_id": origin_id,
            "title_orig": title[:240],
            "title_ja": title[:240],
            "summary_ja": "",
            "url": url,
            "subject_countries": ["JP"],
            "topics": ["国立公文書館", "デジタル画像"],
            "record_date": None,
            "record_date_precision": "unknown",
            "release_kind": "新規電子化",
            "access_status": "全文オンライン（一部制限あり）",
            "event_date": event_date,
            "event_date_precision": "day" if event_date else "unknown",
            "event_note": "国立公文書館 新規デジタル画像追加ページ（外交以外も含む）",
        })
        if len(items) >= 12:
            break
    return items


def parse_jp_mofa(raw: bytes, base_url: str) -> list[dict[str, Any]]:
    text = decode_body(raw, "utf-8")
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>([\s\S]{0,240}?)</a>', text, re.I):
        url = safe_url(base_url, m.group(1))
        title = strip_tags(m.group(2))
        if not url or url in seen or len(title) < 6:
            continue
        if not any(k in title for k in ("外交記録", "公開", "目録", "ファイル")):
            continue
        seen.add(url)
        event_date = parse_japanese_date(title)
        slug = url.rstrip("/").split("/")[-1][:80]
        items.append({
            "source_id": "jp-mofa-archives",
            "source_country": "JP",
            "origin_id": f"mofa:{slug}",
            "title_orig": title[:240],
            "title_ja": title[:240],
            "summary_ja": "",
            "url": url,
            "subject_countries": _guess_countries_ja(title),
            "topics": ["外務省外交史料館", "戦後外交記録"],
            "record_date": None,
            "record_date_precision": "unknown",
            "release_kind": "原本閲覧公開",
            "access_status": "館内閲覧・PDF公開（目録確認）",
            "event_date": event_date,
            "event_date_precision": "day" if event_date else "unknown",
            "event_note": "外務省戦後外交記録公開目録",
        })
        if len(items) >= 15:
            break
    return items


def _is_allowed_mofa_url(url: str) -> bool:
    m = re.match(r"^https?://([a-z0-9.-]+)(?:/|$)", url.strip(), re.I)
    if not m:
        return False
    host = m.group(1).lower()
    return host == "mofa.go.jp" or host.endswith(".mofa.go.jp")


MOFA_EMAIL_KEYWORDS = (
    "外交記録",
    "外交史料館",
    "外交記録公開目録",
    "日本外交文書",
    "所蔵史料",
    "戦後外交記録",
)


def parse_mofa_email(body: str, default_date: str | None = None) -> list[dict[str, Any]]:
    """Parse Japan MOFA official daily email digest into candidate records.

    Only URLs on mofa.go.jp (or subdomains) are accepted; all records start as
    `needs_check` so a human verifies against the official catalogue before publishing.
    (Email registration / IMAP ingestion is NOT enabled until explicitly approved.)
    """
    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for i, line in enumerate(lines):
        if not any(kw in line for kw in MOFA_EMAIL_KEYWORDS):
            continue
        url_match = re.search(r"https?://[^\s<>\"'）)]+", line)
        url = url_match.group(0).rstrip(".,;:") if url_match else ""
        if not url and i + 1 < len(lines):
            nxt = re.search(r"https?://[^\s<>\"'）)]+", lines[i + 1])
            if nxt:
                url = nxt.group(0).rstrip(".,;:")
        if not url or not _is_allowed_mofa_url(url) or url in seen:
            continue
        seen.add(url)
        title = re.sub(r"https?://[^\s<>\"'）)]+", "", line).strip(" ・-　:：")
        if len(title) < 4 and i > 0:
            title = lines[i - 1].strip(" ・-　:：")
        ev_date = parse_japanese_date(line) or default_date
        origin_id = f"mofa-mail:{hashlib.sha256(url.encode('utf-8')).hexdigest()[:12]}"
        items.append({
            "source_id": "jp-mofa-archives",
            "source_country": "JP",
            "origin_id": origin_id,
            "title_orig": title[:240],
            "title_ja": title[:240],
            "summary_ja": "外務省公式新着メール配信から抽出した候補。公式ページ照合後に確定してください。",
            "url": url,
            "subject_countries": _guess_countries_ja(title),
            "topics": ["外務省外交史料館", "メール候補"],
            "record_date": None,
            "record_date_precision": "unknown",
            "release_kind": "公開状態未確認",
            "access_status": "公式発表・PDFリンク要手動確認",
            "review_status": "needs_check",
            "event_date": ev_date,
            "event_date_precision": "day" if ev_date else "unknown",
            "event_note": "外務省公式メール本文パーサーによる候補登録（未照合）",
        })
    return items


def _guess_countries_en(text: str) -> list[str]:
    low = text.lower()
    out: list[str] = []
    mapping = [
        ("US", ("united states", "u.s.", "cia", "white house", "state department", "clinton", "bush", "reagan", "iran-contra")),
        ("GB", ("britain", "british", "uk", "cabinet office", "mi5", "foreign office", "thatcher", "london")),
        ("JP", ("japan", "tokyo", "okinawa", "mofa")),
        ("RU", ("russia", "putin", "yeltsin", "soviet", "kremlin", "moscow")),
        ("CN", ("china", "chinese", "beijing")),
    ]
    for code, kws in mapping:
        if any(k in low for k in kws):
            out.append(code)
    return out


def _guess_countries_ja(text: str) -> list[str]:
    out = ["JP"]
    mapping = [
        ("US", ("米国", "アメリカ", "日米", "沖縄", "クリントン", "ブッシュ")),
        ("CN", ("中国", "日中", "北京")),
        ("RU", ("ロシア", "ソ連", "日露", "日ソ")),
        ("GB", ("英国", "イギリス", "日英")),
        ("KR", ("韓国", "朝鮮", "日韓")),
    ]
    for code, kws in mapping:
        if any(k in text for k in kws):
            out.append(code)
    return out


SOURCES: list[SourceSpec] = [
    SourceSpec(
        meta={
            "id": "us-nsa",
            "name_ja": "米国・National Security Archive (GWU)",
            "name_orig": "National Security Archive (GWU)",
            "country": "US",
            "official_url": "https://nsarchive.gwu.edu/postings/all/full-list",
            "fetch_url": "https://nsarchive.gwu.edu/",
            "method": "HTML (軽量トップ)",
            "priority": "A",
            "cadence": "日次",
            "coverage_note": "トップ掲載の最新Briefing Book（full-listは2.1MBと大きいため軽量入口を使用。既出史料の再掲あり）",
            "terms_note": "2026-12-25 robots.txt確認・200 OK",
        },
        parser=parse_us_nsa,
    ),
    SourceSpec(
        meta={
            "id": "gb-tna",
            "name_ja": "英国・The National Archives",
            "name_orig": "The National Archives (UK)",
            "country": "GB",
            "official_url": "https://www.nationalarchives.gov.uk/news/document-releases/",
            "fetch_url": "https://www.nationalarchives.gov.uk/news/document-releases/",
            "method": "HTML (Document releases)",
            "priority": "A",
            "cadence": "日次",
            "coverage_note": "公式告知ニュースのみ（全移管・全公開を網羅しない。Discovery APIは申請要のため保留）",
            "terms_note": "2026-12-25 robots.txt確認（Crawl-delay: 10s, search=yes, ai-train=no）・200 OK",
        },
        parser=parse_gb_tna,
    ),
    SourceSpec(
        meta={
            "id": "jp-mofa-archives",
            "name_ja": "日本・外務省外交史料館",
            "name_orig": "Diplomatic Archives of the Ministry of Foreign Affairs of Japan",
            "country": "JP",
            "official_url": "https://www.mofa.go.jp/mofaj/annai/honsho/shiryo/",
            "fetch_url": "https://www.mofa.go.jp/mofaj/annai/honsho/shiryo/shozo/ikan.html",
            "method": "手動確認＋公式メール配信予定",
            "priority": "A",
            "cadence": "日次メール＋年6回通常公開確認",
            "coverage_note": "2026-12-25実測でボットUAにHTTP 403。自動再試行は停止し、blocked/manual（手動確認＋公式メール解析下地）で運用。",
            "terms_note": "2026-12-25 HTTP 403（迂回・再試行停止）。通常公開は年5〜6回傾向。",
        },
        parser=parse_jp_mofa,
        auto_fetch=False,
        manual_reason="HTTP 403（自動再試行停止）：公式新着メール配信＋外交史料館お知らせの手動補完へ切替",
    ),
    SourceSpec(
        meta={
            "id": "us-frus",
            "name_ja": "米国・国務省 FRUS",
            "name_orig": "Foreign Relations of the United States (Office of the Historian)",
            "country": "US",
            "official_url": "https://history.state.gov/open/frus-latest",
            "fetch_url": "https://history.state.gov/open/frus-latest.xml",
            "method": "Atom XML",
            "priority": "B",
            "cadence": "日次",
            "coverage_note": "最新刊行10巻のAtomフィード（巻内章の増分は別途進捗表で要確認）",
            "terms_note": "公式Atomフィード・200 OK（米連邦政府作成物）",
        },
        parser=parse_us_frus_atom,
    ),
    SourceSpec(
        meta={
            "id": "us-ndc",
            "name_ja": "米国・NDC 機密解除リスト",
            "name_orig": "National Declassification Center (NARA)",
            "country": "US",
            "official_url": "https://www.archives.gov/declassification/ndc/release-lists",
            "fetch_url": "https://www.archives.gov/declassification/ndc/release-lists",
            "method": "HTML (PDF/Excelリンク)",
            "priority": "B",
            "cadence": "週次",
            "coverage_note": "四半期公開リストのファイル一覧（全文デジタル有無は個別確認）",
            "terms_note": "2026-12-25 200 OK",
        },
        parser=parse_us_ndc,
    ),
    SourceSpec(
        meta={
            "id": "jp-jacar",
            "name_ja": "日本・アジア歴史資料センター (JACAR)",
            "name_orig": "Japan Center for Asian Historical Records",
            "country": "JP",
            "official_url": "https://www.jacar.go.jp/",
            "fetch_url": "https://www.jacar.go.jp/wp/janews/",
            "method": "HTML (新着iframe元)",
            "priority": "B",
            "cadence": "日次",
            "coverage_note": "新着情報一覧（原本公開日ではなく電子化公開・お知らせ中心）",
            "terms_note": "2026-12-25 200 OK",
        },
        parser=parse_jp_jacar,
    ),
    SourceSpec(
        meta={
            "id": "jp-naj",
            "name_ja": "日本・国立公文書館",
            "name_orig": "National Archives of Japan",
            "country": "JP",
            "official_url": "https://www.archives.go.jp/owning/new/",
            "fetch_url": "https://www.archives.go.jp/owning/new/",
            "method": "HTML (Shift_JIS)",
            "priority": "B",
            "cadence": "週次",
            "coverage_note": "新規デジタル画像追加一覧（外交以外も含むため要選別）",
            "terms_note": "2026-12-25 200 OK",
        },
        parser=parse_jp_naj,
        encoding="cp932",
    ),
    SourceSpec(
        meta={
            "id": "gb-dbpo",
            "name_ja": "英国・FCDO Historians / DBPO",
            "name_orig": "FCDO Historians Online Publications",
            "country": "GB",
            "official_url": "https://www.gov.uk/government/publications/fco-historians-online-publications",
            "fetch_url": "https://www.gov.uk/government/publications/fco-historians-online-publications",
            "method": "HTML (GOV.UK)",
            "priority": "B",
            "cadence": "週次",
            "coverage_note": "DBPO等の編集史料集・関連刊行物（商用DB購読制限に注意）",
            "terms_note": "2026-12-25 200 OK",
        },
        parser=parse_gb_dbpo,
    ),
]

SOURCES_BY_ID: dict[str, SourceSpec] = {s.meta["id"]: s for s in SOURCES}

# Manually verified reference seed for sources blocked by WAF (no bypass performed)
MANUAL_SEED_RECORDS: list[dict[str, Any]] = [
    {
        "source_id": "jp-mofa-archives",
        "source_country": "JP",
        "origin_id": "mofa:pressit_000001_04667",
        "title_orig": "FY2026 Special Release of Diplomatic Records (14 Files from 1995)",
        "title_ja": "令和8年度 特別審査外交記録公開（1995年外交記録 14ファイル）",
        "summary_ja": "外務省の年末特別公開（2026-12-23報道発表）。1995年村山・クリントン会談、訪中、震災国際支援など14冊。自動取得停止（403）のため手動登録シード。",
        "url": "https://www.mofa.go.jp/mofaj/press/release/pressit_000001_04667.html",
        "subject_countries": ["JP", "US", "CN"],
        "topics": ["外務省外交史料館", "特別公開", "戦後外交記録", "手動確認"],
        "record_date": "1995",
        "record_date_precision": "year",
        "release_kind": "原本閲覧公開",
        "access_status": "公式発表・PDFリンク要手動確認",
        "review_status": "needs_check",
        "event_date": "2026-12-23",
        "event_date_precision": "day",
        "event_note": "2026-12-23 特別審査14冊（手動シード登録・11/30通常公開と区別）",
    },
    {
        "source_id": "jp-mofa-archives",
        "source_country": "JP",
        "origin_id": "mofa:files-101125911",
        "title_orig": "MOFA Regular Release of Diplomatic Records (Nov 30, 2026 Summary PDF)",
        "title_ja": "外務省 外交記録 通常公開（2026年11月30日・概要PDF）",
        "summary_ja": "2026年11月30日の通常公開分。シアトルAPEC日中首脳/外相会談（2026-1041）、日米半導体（1109）、中国WTO/APEC（1112）、ウルグアイラウンド農業（1113）等の概要PDF。",
        "url": "https://www.mofa.go.jp/mofaj/files/101125911.pdf",
        "subject_countries": ["JP", "US", "CN"],
        "topics": ["外務省外交史料館", "通常公開", "APEC", "通商", "手動確認"],
        "record_date": "1993-1995",
        "record_date_precision": "range",
        "release_kind": "原本閲覧公開",
        "access_status": "概要PDF・個票アクセス要手動確認",
        "review_status": "needs_check",
        "event_date": "2026-11-30",
        "event_date_precision": "day",
        "event_note": "2026-11-30 通常公開（12/23特別審査14冊と区別・Dots確認済み概要PDF）",
    },
]
