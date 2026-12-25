# Diplomatic Archives Feed / 外交史料公開速報（日米英）

A bilingual (Japanese / English) catalog tracking newly released, declassified, and digitized diplomatic archive records from the United States, United Kingdom, and Japan.

- **Languages**: Full `日本語 / EN` UI toggle with concise topic notes ("what this file is about") beside every title.
- **Sources (US / UK / JP)**:
  - **US**: National Security Archive (GWU), FRUS Atom feed (`history.state.gov`), NDC Release Lists
  - **UK**: The National Archives (`document-releases`), FCDO Historians / DBPO datasets
  - **JP**: MOFA Diplomatic Archives *(HTTP 403 on bot UA; surfaced as error + manual reference seed, no bypass)*, JACAR, National Archives of Japan
- **Stack**: Zero-dependency Python backend (SQLite WAL + differential runner) + static two-pane frontend (auto-switches between live local API and `./data/snapshot.json` for Cloudflare static hosting).

## Local Usage

```bash
# Baseline fetch (does not flood as brand-new alerts)
python3 -m app.runner --baseline

# Incremental diff check
python3 -m app.runner

# Enrich topic labels and export static Cloudflare bundle (dist/)
python3 -m scripts.enrich_and_export

# Local web UI (http://127.0.0.1:8795)
python3 -m app.server 8795

# Unit tests
python3 -m unittest -v tests/test_core.py
```

## Deploy (Cloudflare)

```bash
npx wrangler deploy
```

> Uses `wrangler.jsonc` Static Assets (`./dist`). Automated external posting is disabled by design.
