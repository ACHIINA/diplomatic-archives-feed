"""Sync runner with file-lock overlap guard and safe error retention."""
from __future__ import annotations

import fcntl
import sys
from pathlib import Path
from typing import Any

from .adapters import FetchError, MANUAL_SEED_RECORDS, SOURCES, SOURCES_BY_ID, fetch_bytes
from .db import (
    DEFAULT_DB_PATH,
    closing_conn,
    init_db,
    record_check,
    upsert_record,
    upsert_source,
    utc_now_iso,
)

LOCK_PATH = Path(__file__).resolve().parent.parent / "data" / "sync.lock"


def sync_sources(
    db_path: Path = DEFAULT_DB_PATH,
    *,
    source_ids: list[str] | None = None,
    baseline: bool = False,
    seed_manual: bool = True,
) -> list[dict[str, Any]]:
    init_db(db_path)
    lock_file = db_path.parent / "sync.lock"
    lock_file.parent.mkdir(parents=True, exist_ok=True)
    with open(lock_file, "a+", encoding="utf-8") as lf:
        try:
            fcntl.flock(lf.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return [{"source_id": "*", "status": "skipped", "error": "別の巡回処理が実行中です"}]

        specs = [SOURCES_BY_ID[sid] for sid in source_ids] if source_ids else SOURCES
        results: list[dict[str, Any]] = []
        with closing_conn(db_path) as conn:
            for spec in SOURCES:
                upsert_source(conn, spec.meta)
            if seed_manual:
                for rec in MANUAL_SEED_RECORDS:
                    upsert_record(conn, rec, is_baseline=baseline)
            conn.commit()

            for spec in specs:
                sid = spec.meta["id"]
                started = utc_now_iso()
                if not spec.auto_fetch:
                    finished = utc_now_iso()
                    msg = spec.manual_reason or "手動確認対象（自動再試行停止）"
                    record_check(
                        conn,
                        sid,
                        started,
                        finished,
                        "blocked_manual",
                        http_status=403,
                        error_message=msg,
                    )
                    conn.commit()
                    results.append({
                        "source_id": sid,
                        "status": "blocked_manual",
                        "http_status": 403,
                        "error": msg,
                    })
                    continue
                try:
                    http_status, raw, _ = fetch_bytes(spec.meta["fetch_url"])
                    if not raw or len(raw) < 64:
                        raise FetchError("空または異常に短いレスポンス", http_status=http_status)
                    items = spec.parser(raw, spec.meta["fetch_url"])
                    if len(items) == 0:
                        raise FetchError(
                            "抽出件数0件（パーサー破損またはページ構造変更の可能性）",
                            http_status=http_status,
                        )
                    new_count = 0
                    event_count = 0
                    for item in items:
                        is_new, added_ev, _ = upsert_record(conn, item, is_baseline=baseline)
                        if is_new:
                            new_count += 1
                        if added_ev:
                            event_count += 1
                    finished = utc_now_iso()
                    record_check(
                        conn,
                        sid,
                        started,
                        finished,
                        "ok",
                        http_status=http_status,
                        item_count=len(items),
                        new_count=new_count,
                        event_count=event_count,
                    )
                    conn.commit()
                    results.append({
                        "source_id": sid,
                        "status": "ok",
                        "http_status": http_status,
                        "item_count": len(items),
                        "new_count": new_count,
                        "event_count": event_count,
                    })
                except FetchError as e:
                    finished = utc_now_iso()
                    record_check(
                        conn,
                        sid,
                        started,
                        finished,
                        "error",
                        http_status=e.http_status,
                        error_message=str(e),
                    )
                    conn.commit()
                    results.append({
                        "source_id": sid,
                        "status": "error",
                        "http_status": e.http_status,
                        "error": str(e),
                    })
                except Exception as e:
                    finished = utc_now_iso()
                    record_check(
                        conn,
                        sid,
                        started,
                        finished,
                        "error",
                        error_message=f"{type(e).__name__}: {e}",
                    )
                    conn.commit()
                    results.append({
                        "source_id": sid,
                        "status": "error",
                        "error": f"{type(e).__name__}: {e}",
                    })
        return results


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    baseline = "--baseline" in args
    only_a = "--priority-a" in args
    sids = [s.meta["id"] for s in SOURCES if s.meta["priority"] == "A"] if only_a else None
    results = sync_sources(source_ids=sids, baseline=baseline)
    for r in results:
        if r["status"] == "ok":
            print(f"[OK] {r['source_id']}: items={r['item_count']} new={r['new_count']} events={r['event_count']}")
        else:
            print(f"[{r['status'].upper()}] {r['source_id']}: {r.get('error')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
