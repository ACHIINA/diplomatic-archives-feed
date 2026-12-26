# Diplomatic Archives Feed / 外交史料公開速報

[公開版を開く](https://diplomatic-archives-feed.archive-notes.workers.dev/) · [電子化状況](https://diplomatic-archives-feed.archive-notes.workers.dev/#digitization) · [収集元の定義](app/adapters.py) · [公開データ](dist/data/snapshot.json)

**7か国・13の情報源**から、外交文書の公開、機密解除、電子化、史料集の刊行を日英で確認できる目録です。公開予定と公開済みの情報を分け、各項目から原典を参照できます。掲載対象は各機関の告知や目録の一部です。

A Japanese–English catalog of diplomatic records, declassification notices, digitization updates and documentary editions from **13 sources in seven countries**. The public site serves a dated snapshot. Eleven sources support automated retrieval and two require manual checks. Some entries are curated by hand.

## 収集対象 / Coverage

| 国 / Country | 情報源 / Sources | 取得方法・対象 |
| --- | --- | --- |
| 米国 / US | National Security Archive (GWU) · FRUS · National Declassification Center | Briefing Book、国務省の最新刊行フィード、機密解除リストを取得。大統領記録の公開予告は手動補完 |
| 英国 / UK | The National Archives · FCDO Historians / DBPO | 文書公開の告知と外交史料集の刊行情報を取得 |
| 日本 / Japan | 外務省外交史料館 · JACAR · 国立公文書館 | 外交史料館は手動確認。後者2件は新着情報と画像の追加情報を取得 |
| 韓国 / South Korea | 外交部外交史料館 | 公開目録の入口を取得し、報道発表などを手動補完 |
| 豪州 / Australia | National Archives of Australia | 年次の閣議文書公開を手動確認 |
| ドイツ / Germany | Bundesarchiv · Institut für Zeitgeschichte (AAPD) | 閣議議事録と外交文書集の刊行情報を取得。AAPDは手動補完あり |
| スイス / Switzerland | Dodis (DDS) | 外交文書集の刊行情報を取得し、年次公開の情報を手動補完 |

[巡回処理](app/runner.py)は実行時に11件を自動取得します。日本の外交史料館（HTTP 403）と豪州国立公文書館（タイムアウト）は自動取得を停止し、手動確認の対象にしています。取得に失敗した場合は前回の記録を保持します。

## 閲覧と確認 / Reading the catalog

- **史料一覧と公開予定**を別々に表示します。予定日を過ぎても自動で公開済みにはなりません。公開の有無は原典で確認してください。
- **公開種別とデジタル公開状況**を分けて表示します。館内で閲覧可能でも、オンラインで全文を読めるとは限りません。史料の作成時期と公開日も区別しています。
- **詳細画面**では原典IDとURLを確認し、Fontes向けの未スキャン史料情報（`fontes-scan-pending/v1`）をJSONとしてコピーできます。

## 電子化状況 / Digitization

[電子化状況タブ](https://diplomatic-archives-feed.archive-notes.workers.dev/#digitization)では、米国大統領図書館14館（フーヴァー〜オバマ）の文書資料を比較できます。年代順のほか、推定ページ数・公開スキャン数・公開率の降順に並べ替えられます。棒の右端は最高公開率または100%に切り替えられます。

The Digitization tab compares estimated textual holdings and online scans at 14 U.S. presidential libraries. Its dated NARA snapshot is independent of the release feed. The share measures catalog coverage, not the proportion digitized across all platforms.

### 設計マップ

```mermaid
flowchart LR
    nav[上部タブ] --> feed[史料一覧・公開予定・巡回状況]
    nav --> dig[電子化状況]
    api[ローカルAPI または 公開用の史料データ] --> feed
    data[館別の集計データ digitization.json] --> dig
    dig --> totals[14館の合計と館別比較]
    totals -->|館名を選択| nara[NARAの館別ページ]
```

- [NARAの館別一覧](https://www.archives.gov/findingaid/presidential-library-explorer/list)の2026年12月26日取得分を使用。全体の公開率は、公開スキャン数合計3,100,563 ÷ 推定ページ数合計673,521,400 × 100 ≈ **0.460%** です。NARA目録に未掲載の電子化資料は含みません。
- [単体パネルの取得時点のデータ](https://github.com/ACHIINA/presidential-libraries-panel/blob/34895bc2411e3acb2e5fd7a516a548d60d99c3f4/index.html#L238)を [static/digitization.json](static/digitization.json) に転記しています。史料の再巡回では更新されません。更新時は原表の取得日と14館の件数を同時に差し替え、公開用ファイルを再出力します。

## 起動 / Local usage

リポジトリのルートで実行します。Python 3.10以降の標準ライブラリを使用します。巡回処理には `fcntl` が必要です（macOS・Linux）。

**同梱の公開データを閲覧する場合** / Browse the bundled snapshot

```bash
python3 -m http.server 8795 --bind 127.0.0.1 --directory dist
```

**各情報源から収集する場合** / Build a local SQLite catalog

```bash
python3 -m app.runner --baseline  # 初回のみ。既存の記録を新着扱いにしない
python3 -m app.server 8795
```

どちらか一方を起動し、[ローカル版](http://127.0.0.1:8795/)を開きます。ローカルAPIでは確認状態をSQLiteに保存し、静的版ではブラウザ内に保存します。

## 更新とテスト / Updates and tests

```bash
python3 -m app.runner                  # 2回目以降の差分取得
python3 -m scripts.enrich_and_export   # 日英の解説を付けて dist/ を再生成
python3 -m unittest discover -s tests -v
```

公開版は [Cloudflare Workers の静的アセット設定](wrangler.jsonc)で `dist/` を配信します。公開データの更新には再出力と再デプロイ（`npx wrangler deploy`）が必要です。出力時点と各情報源の状態は [snapshot.json](dist/data/snapshot.json) の `summary.exported_at` と `sources[].last_status` で確認できます。

`python3 -m scripts.generate_x_drafts --limit 5` はローカルの記録から日英の投稿下書きを出力します。外部への自動投稿は行いません。
