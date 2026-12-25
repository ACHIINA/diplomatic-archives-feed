"""Generate bilingual (JA/EN) X post drafts for newly observed archive records.

Never auto-posts to X. Outputs a reviewable Markdown draft so a human verifies
every date, provenance note, and URL before posting.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from app.db import DEFAULT_DB_PATH, closing_conn

FLAG = {
    "US": "🇺🇸",
    "GB": "🇬🇧",
    "JP": "🇯🇵",
    "KR": "🇰🇷",
    "AU": "🇦🇺",
    "DE": "🇩🇪",
    "CH": "🇨🇭",
}


def build_draft_md(records: list[dict], site_url: str = "https://diplomatic-archives-feed.archive-notes.workers.dev") -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"# X 投稿下書き（自動生成 / 要本人確認）— {now}",
        "",
        "> 誤報防止のため、投稿前に **①初公開か再掲か ②作成日と公開日の区別 ③原典URLの生存** を必ず目視確認してください。",
        "",
    ]
    if not records:
        lines.append("対象となる新規・公開予定レコードはありません。")
        return "\n".join(lines) + "\n"

    for r in records:
        flag = FLAG.get(r["source_country"], "🌐")
        date_str = r["event_date"] or "日付未確認"
        about_ja = r.get("about_ja") or r["release_kind"]
        about_en = r.get("about_en") or r["release_kind"]
        title_ja = r.get("title_ja") or r["title_orig"]
        title_en = r["title_orig"]
        lines.extend([
            f"## {flag} {title_ja}",
            "",
            "**日本語案**",
            f"{flag} [{r['release_kind']}] {title_ja}",
            f"内容：{about_ja} ／ 日付：{date_str}",
            f"原典：{r['url']}",
            f"一覧：{site_url}",
            "",
            "**English draft**",
            f"{flag} {title_en}",
            f"Topic: {about_en} | Date: {date_str}",
            f"Source: {r['url']}",
            f"Index: {site_url}",
            "",
            "---",
            "",
        ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--upcoming-only", action="store_true")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    with closing_conn(args.db) as conn:
        if args.upcoming_only:
            rows = conn.execute(
                "SELECT * FROM records WHERE release_kind = '公開予定' ORDER BY COALESCE(event_date, '9999') ASC LIMIT ?",
                (args.limit,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM records WHERE release_kind != '公開予定' ORDER BY COALESCE(event_date, '') DESC, id DESC LIMIT ?",
                (args.limit,),
            ).fetchall()
        records = [dict(r) for r in rows]

    md = build_draft_md(records)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(md, encoding="utf-8")
        print(f"Wrote X drafts ({len(records)} items) to {args.out}")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
