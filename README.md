# Diplomatic Archives Feed / 外交史料公開速報

[公開版を開く](https://diplomatic-archives-feed.archive-notes.workers.dev/) · [公開予定](https://diplomatic-archives-feed.archive-notes.workers.dev/#upcoming) · [電子化状況](https://diplomatic-archives-feed.archive-notes.workers.dev/#digitization) · [収集元の定義](app/adapters.py) · [公開データ](dist/data/snapshot.json)

**7か国・13の情報源**から、外交文書の公開、機密解除、電子化、史料集の刊行を日英で確認できる目録です。公開予定と公開済みの情報を分け、各項目から原典を参照できます。掲載対象は各機関の告知や目録の一部です。

A Japanese–English catalog of diplomatic records, declassification notices, digitization updates and documentary editions from **13 sources in seven countries**. The public site combines a dated catalog with a separate daily notice report. Eleven sources support automated retrieval and two require manual checks. Some entries are curated by hand.

## 収集対象 / Coverage

| 国 / Country | 情報源 / Sources | 取得方法・対象 |
| --- | --- | --- |
| 米国 / US | National Security Archive (GWU) · FRUS · National Declassification Center | Briefing Book、国務省の最新刊行フィード、機密解除リストを取得。大統領記録の公開予告は別途NARAの一覧とPDFを確認 |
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

## 公開予定 / Upcoming releases

月間カレンダーは日曜始まりで、最初に直近の予定日を選択します。日付を選ぶと、その日の全件と原典へのリンクを表示します。矢印キーで日を移動でき、「前の予定日」「次の予定日」で月をまたいで移動できます。「一覧」は全期間の予定を日付順に表示します。

「今日」は日本時間で判定します。タブの件数は今日以降の全予定、年月の横はその月の予定、日付に付いた数字はその日の予定件数です。

[公開予定タブ](https://diplomatic-archives-feed.archive-notes.workers.dev/#upcoming)は、基礎目録と[予告の巡回結果](https://github.com/ACHIINA/diplomatic-archives-feed/blob/notice-data/notices.json)を原典IDで突き合わせます。新規の予告はこのタブに反映し、基礎目録の史料件数やSQLiteの確認状態には影響しません。

- **公式予告**と**年次見込み**のうち、日本時間で今日以降の日付があるものが件数の対象です。過ぎた予定と日付未確定の情報は別に表示します。公開済みへの自動変更はありません。
- [米国NARA](https://www.archives.gov/foia/pra-notifications)は一覧上位40通を対象に、未取得のPDFを1回最大20通確認します。初期照合は2026年12月26日。PA 2026-119以降（予定日経過を確認した2026-123を除く）を対象とし、通知番号と本文の予定日が対応するときだけ日付を表示します。延長・特権主張により変更の可能性があります。新しい番号やURLを検出しても、同じURLのPDF差し替えは追跡しません。
- [日本の外務省](https://www.mofa.go.jp/mofaj/public/suishiniinkai.html)の会合は審査情報として表示します。[第41回会合](https://www.mofa.go.jp/mofaj/press/release/pressit_000001_04416.html)は1996年の要人往来に関する審査です。
- スイスはDodisの刊行予告本文、豪州は年次公開の原則を確認します。英国の公文書公開ニュース、ドイツのAAPD、韓国の外交史料館の告知は、予告に該当する表現を含む候補のみを日付未確定として表示します。各国の全予告を網羅するものではありません。
- [GitHub Actions](https://github.com/ACHIINA/diplomatic-archives-feed/actions/workflows/notices.yml)の開始予定は毎日07:17 JSTです。取得に失敗した国では前回分を保持します。「予告の巡回」を開くと、国別の成否と原典を確認できます。公開サイトはGitHubの公開JSONを読み、障害時は同梱版に戻ります。

ローカルでの試行には Poppler の `pdftotext` を用意し、`python3 -m scripts.watch /tmp/notices.json` を実行します。指定ファイルがあれば前回分として読みます。HTTPのローカル版は同梱JSONを参照します。

## 電子化状況 / Digitization

[電子化状況タブ](https://diplomatic-archives-feed.archive-notes.workers.dev/#digitization)では、米国大統領図書館14館（フーヴァー〜オバマ）の文書資料を比較できます。年代順のほか、推定ページ数・公開スキャン数・公開率の降順に並べ替えられます。棒の右端は最高公開率または100%に切り替えられます。

The Digitization tab compares estimated textual holdings and online scans at 14 U.S. presidential libraries. Its dated NARA snapshot is independent of the release feed. The share measures catalog coverage, not the proportion digitized across all platforms.

### 設計マップ

```mermaid
flowchart LR
    nav[上部タブ] --> feed[史料一覧・巡回状況]
    nav --> upcoming[公開予定タブ]
    watch[7か国の発表ページ] -->|毎朝の巡回| report[予告データ notices.json]
    report -->|取得失敗時は前回分を保持| merge[原典IDで照合]
    api --> merge
    merge --> upcoming
    upcoming --> plans[公式予告・年次見込み]
    plans --> calendar[月間カレンダー]
    calendar -->|日付を選択| daily[当日の予定と原典]
    plans --> list[日付順の一覧]
    upcoming --> review[審査情報・日付未確定]
    upcoming --> past[予定日経過・公開未確認]
    nav --> dig[電子化状況]
    api[ローカルAPI または 公開用の史料データ] --> feed
    data[館別の集計データ digitization.json] --> dig
    dig --> totals[14館の合計と館別比較]
    totals -->|館名を選択| nara[NARAの館別ページ]
```

- [NARAの館別一覧](https://www.archives.gov/findingaid/presidential-library-explorer/list)の2026年12月26日取得分を使用。全体の公開率は、公開スキャン数合計3,100,563 ÷ 推定ページ数合計673,521,400 × 100 ≈ **0.460%** です。NARA目録に未掲載の電子化資料は含みません。
- 原表から取得した館別の数値、取得日、出典URLを [static/digitization.json](static/digitization.json) に保存しています。史料の再巡回では更新されません。更新時は原表の取得日と14館の件数を同時に差し替え、公開用ファイルを再出力します。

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

公開版は [Cloudflare Workers の静的アセット設定](wrangler.jsonc)で `dist/` を配信します。基礎目録の更新には再出力と再デプロイ（`npx wrangler deploy`）が必要です。出力時点と各情報源の状態は [snapshot.json](dist/data/snapshot.json) の `summary.exported_at` と `sources[].last_status` で確認できます。

`python3 -m scripts.generate_x_drafts --limit 5` はローカルの記録から日英の投稿下書きを出力します。外部への自動投稿は行いません。
