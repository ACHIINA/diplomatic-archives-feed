"""Enrich all records with concise JA/EN topic notes and export static snapshot for Cloudflare."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from app.db import DEFAULT_DB_PATH, closing_conn, get_record_detail, init_db, normalize_text, utc_now_iso

ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = ROOT / "static"
DIST_DIR = ROOT / "dist"

# Keyed by origin_id. Adds accurate "what this file/release is about" tags & summaries in JA and EN.
ENRICHMENT: dict[str, dict[str, str]] = {
    # --- UK ---
    "tna-news:latest-release-of-files-by-cabinet-office": {
        "about_ja": "英内閣府の機密解除公開告知",
        "about_en": "UK Cabinet Office release notice",
        "title_ja": "英国立公文書館：内閣府ファイルの最新公開告知",
        "title_orig_clean": "Latest release of files by Cabinet Office",
        "summary_ja": "英国立公文書館（TNA）による内閣府所管文書の公開告知ニュース。個別ファイル番号・デジタル有無はリンク先で確認。",
        "summary_en": "TNA news announcement covering newly opened UK Cabinet Office files. Check linked catalogue entries for references and digital availability.",
    },
    "tna-news:more-than-600-government-files-released": {
        "about_ja": "英20年ルール・600点超公開",
        "about_en": "20-year rule: 600+ UK files",
        "title_ja": "英国立公文書館：20年ルールに基づく600点超の政府文書公開",
        "title_orig_clean": "More than 600 government files released under 20-year rule",
        "summary_ja": "英国の20年公開原則に基づき、600点以上の政府ファイルを公開した告知記事。対象省庁や外交関連ファイルの個別確認用。",
        "summary_en": "Release notice for more than 600 UK government files opened under the 20-year rule.",
    },
    "tna-news:cabinet-office-records-released": {
        "about_ja": "英首相・内閣府文書の新規公開",
        "about_en": "PM & Cabinet Office papers",
        "title_ja": "英国立公文書館：内閣府・歴代首相文書の最新公開",
        "title_orig_clean": "Latest release of Cabinet Office and Prime Ministers' papers",
        "summary_ja": "英国の内閣府および首相官邸（PREM/CAB系）の最新公開告知。館内閲覧中心のため電子化の有無は個別確認。",
        "summary_en": "Announcement of newly transferred UK Cabinet Office and Prime Ministers' papers at The National Archives.",
    },
    "tna-news:latest-release-of-files-from-mi5": {
        "about_ja": "英MI5（情報機関）文書公開",
        "about_en": "UK MI5 intelligence files",
        "title_ja": "英国立公文書館：MI5（保安局）ファイルの最新公開",
        "title_orig_clean": "Latest release of files from MI5",
        "summary_ja": "英国の保安局（MI5）関連ファイルの公開告知。冷戦期の諜報・防諜・外交背景を調べる入口。",
        "summary_en": "TNA announcement of newly released UK Security Service (MI5) records.",
    },
    "fcdo:d74ba58bc3c2": {
        "about_ja": "英外務省DBPO出版物一覧CSV",
        "about_en": "FCDO publications dataset CSV",
        "title_ja": "英FCDO歴史家室：オンライン出版物データセット（CSV）",
        "title_orig_clean": "FCDO Historians: Online Publications Dataset (CSV)",
        "summary_ja": "英国外務・英連邦・開発省（FCDO）歴史家室が公開するオンライン刊行物の一覧データ（CSV形式）。DBPO関連出版物の確認用。",
        "summary_en": "Structured CSV dataset listing online historical publications by the UK FCDO Historians.",
    },
    "fcdo:e45b5146ee4a": {
        "about_ja": "英国外交官名簿データ（XML）",
        "about_en": "British Diplomats Directory XML",
        "title_ja": "英国外交官ディレクトリ（構造化データ・XML）",
        "title_orig_clean": "British Diplomats Directory (XML dataset)",
        "summary_ja": "英国歴代外交官・大使の任地と在任期間を収録したXMLリファレンスデータ（米国務省歴史家室ミラー）。史料上の人物特定に有用。",
        "summary_en": "XML reference dataset of British diplomats and postings, hosted by the Office of the Historian.",
    },
    # --- JP ---
    "mofa:pressit_000001_04667": {
        "about_ja": "特別審査・1995年外交記録14冊",
        "about_en": "Special release: 1995 files (14)",
        "title_ja": "令和8年度 特別審査外交記録公開（1995年外交記録 14ファイル）",
        "title_orig_clean": "FY2026 Special Release of Diplomatic Records (14 Files from 1995)",
        "summary_ja": "外務省の年末特別公開（2026-12-23報道発表）。1995年村山・クリントン会談、訪中、震災国際支援など14冊。403のため手動登録（11/30通常公開と区別）。",
        "summary_en": "Japan MOFA year-end special release (Dec 23, 2026) opening 14 diplomatic files from 1995. Manually seeded (auto-fetch paused on HTTP 403).",
    },
    "mofa:files-101125911": {
        "about_ja": "通常公開・APEC/半導体/WTO等",
        "about_en": "Regular release: APEC, chips, WTO",
        "title_ja": "外務省 外交記録 通常公開（2026年11月30日・概要PDF）",
        "title_orig_clean": "MOFA Regular Release of Diplomatic Records (Nov 30, 2026 Summary PDF)",
        "summary_ja": "2026年11月30日の通常公開分。シアトルAPEC日中首脳/外相会談（2026-1041）、日米半導体（1109）、中国WTO/APEC（1112）、ウルグアイラウンド農業（1113）等。12/23特別公開とは別区分。",
        "summary_en": "Nov 30, 2026 regular release summary PDF covering Seattle APEC talks (2026-1041), US-Japan semiconductors (1109), China WTO/APEC (1112), and Uruguay Round agriculture (1113).",
    },
    # --- KR / AU / DE / CH ---
    "kr-mofa:press-377063": {
        "about_ja": "韓国1995年外交文書・2,621冊",
        "about_en": "ROK 1995 release (2,621 vols)",
        "title_ja": "韓国外交部 第33次外交文書公開（1995年中心・2,621冊約37万頁）",
        "title_orig_clean": "33rd ROK Diplomatic Records Release (2,621 vols, 1995)",
        "summary_ja": "村山談話、金泳三訪米、江沢民訪韓など1995年を中心とした外交記録の一般公開（2026-03-31発表）。",
        "summary_en": "2026-03-31 release of 2,621 volumes (~370k pages) of South Korean diplomatic records centered on 1995.",
    },
    "kr-mois:131538": {
        "about_ja": "韓国大統領記録・7.1万件電子化",
        "about_en": "ROK presidential online (71k)",
        "title_ja": "韓国 大統領記録7.1万件オンライン公開（2026年12月）",
        "title_orig_clean": "ROK Presidential Archives Online Release (71,000 records)",
        "summary_ja": "南北国連加盟、ASEAN+3/EAS、半導体・電池、物流・住宅政策等を含むオンライン公開（年間10.2万件）。2027年は年100万件目標。",
        "summary_en": "Online release of 71,000 South Korean presidential records covering ASEAN+3/EAS, semiconductors, logistics, and domestic policy.",
    },
    "au-naa:cabinet-2005": {
        "about_ja": "豪州2005年閣議文書（20年規則）",
        "about_en": "AU 2005 Cabinet records",
        "title_ja": "豪州国立公文書館：2005年閣議文書公開（20年ルール）",
        "title_orig_clean": "National Archives of Australia: 2005 Cabinet Records Release",
        "summary_ja": "EAS（JH2005/34）、WTO・FTA（/85）、ASEAN TAC（/199）、対中FTA（/225）、APEC 2007方針（/257）等。公式短要約はAI生成のため原文確認要。",
        "summary_en": "2005 Australian Cabinet release under the 20-year rule covering EAS, WTO/FTAs, China FTA, and APEC 2007 policy.",
    },
    "au-naa:cabinet-2006-planned": {
        "about_ja": "予定：豪州2006年閣議文書",
        "about_en": "Planned: AU 2006 Cabinet",
        "title_ja": "【公開予定】豪州 2006年閣議文書（20年ルール年次公開見込み）",
        "title_orig_clean": "Australia 2006 Cabinet Records (Expected Jan 1, 2027)",
        "summary_ja": "豪州20年ルールに基づく2027年1月1日公開見込みの閣議文書。実公開・全文URLは期日後に公式確認が必要。",
        "summary_en": "Expected annual release of 2006 Australian Cabinet records on Jan 1, 2027 (verify after release).",
    },
    "de-aapd:1995-vol": {
        "about_ja": "独外交文書集 AAPD 1995（2巻）",
        "about_en": "Germany AAPD 1995 (2 vols)",
        "title_ja": "ドイツ外交文書集 AAPD 1995（2巻・1,906頁）",
        "title_orig_clean": "AAPD 1995: Documents on German Foreign Policy (2 vols)",
        "summary_ja": "NATO拡大、ユーロ導入議論、対露外交、国連改革、アジア外交を収録した編集史料集（2026-12-07刊行発表）。",
        "summary_en": "Two-volume edited compilation of 1995 German foreign policy documents covering NATO enlargement, the euro, Russia, and Asia.",
    },
    "ch-dodis:dds-1996-planned": {
        "about_ja": "予定：スイスDDS 1996年版",
        "about_en": "Planned: Swiss DDS 1996",
        "title_ja": "【公開予定】スイス外交文書集 DDS 1996年版（2027年元日刊行予定）",
        "title_orig_clean": "Diplomatic Documents of Switzerland (DDS) 1996 — Launch Notice",
        "summary_ja": "江沢民訪問、EU交渉、スイス銀行休眠資産問題、ボスニア戦後秩序等を収録予定。実公開後に公式確認。",
        "summary_en": "Scheduled Jan 1, 2027 launch of DDS 1996 covering EU talks, dormant accounts, Bosnia, and Jiang Zemin's visit.",
    },
    "ch-dodis:dds-1995": {
        "about_ja": "スイス外交文書集 DDS 1995年版",
        "about_en": "Swiss DDS 1995 volume",
        "title_ja": "スイス外交文書集 DDS 1995年版（新規公開）",
        "title_orig_clean": "New Documents on Swiss Foreign Policy 1995 (DDS)",
        "summary_ja": "EU交渉、アジア・中南米外交、難民政策等を収録した年次編集史料集（2026-01-01公開）。",
        "summary_en": "Annual DDS 1995 edited collection covering Swiss EU negotiations, Asia/Latin America, and refugee policy.",
    },
    # --- 2027 U.S. PRA Upcoming ---
    "nara-pra:plwjc-2026-127": {
        "about_ja": "予定：クリントン対中・対日通商1.2万頁",
        "about_en": "Planned: Clinton China/Japan (12.8k pp.)",
        "title_ja": "【公開予定】クリントン図書館 PA 2026-127（12,788頁＋電子資料2,855点）",
        "title_orig_clean": "Clinton Library PA 2026-127 (12,788 pp. + 2,855 electronic)",
        "summary_ja": "Bader対中2,015頁（1998–99・アジア通貨危機含む）、Lieberthalアジア2,464頁、Suettinger対日通商179頁、福祉改革727頁、政府閉鎖551頁等。期日到来のみで公開済にしない。",
        "summary_en": "Upcoming PRA release: Bader China (2,015 pp., 1998–99), Lieberthal Asia (2,464 pp.), Suettinger Japan trade (179 pp.), welfare reform & shutdown files.",
    },
    "nara-pra:plgwb-2027-013": {
        "about_ja": "予定：ブッシュ子IT・対中7.7万頁",
        "about_en": "Planned: Bush43 IT/China (77k pp.)",
        "title_ja": "【公開予定】ブッシュ子図書館 PA 2027-013（77,002頁予定）",
        "title_orig_clean": "Bush43 Library PA 2027-013 (77,002 pp. scheduled)",
        "summary_ja": "IT・計算技術9,735頁、対中政策3,359頁、国内政策評議会10,382頁等を含む開示予告。処理済みと実公開を区別。",
        "summary_en": "Scheduled PRA release covering IT/computing (9,735 pp.), China policy (3,359 pp.), and Domestic Policy Council (10,382 pp.).",
    },
    "nara-pra:plbho-2027-017": {
        "about_ja": "予定：オバマイラン核合意64頁",
        "about_en": "Planned: Obama Iran deal (64 pp.)",
        "title_ja": "【公開予定】オバマ図書館 PA 2027-017（イラン核合意関連64頁開示予定）",
        "title_orig_clean": "Obama Library PA 2027-017 (Iran deal: 64 pp. open)",
        "summary_ja": "イラン核合意関連64頁の開示予定、7,477頁は非公開維持予定のPRA通知。",
        "summary_en": "PRA notification proposing release of 64 pages on the Iran nuclear deal (7,477 pages proposed withheld).",
    },
    "jacar-news:2767": {
        "about_ja": "JACARオンライン講座動画",
        "about_en": "JACAR seminar video release",
        "title_ja": "アジ歴オンラインセミナー動画公開のお知らせ",
        "title_orig_clean": "JACAR online seminar video release notice",
        "summary_ja": "アジア歴史資料センター（JACAR）のオンラインセミナー動画公開案内。一次史料本体ではなく利用・解説コンテンツの更新。",
        "summary_en": "Notice that a recorded JACAR online seminar video is now available (commentary resource, not a new primary file).",
    },
    "jacar-news:2763": {
        "about_ja": "大分大史料の閲覧復旧案内",
        "about_en": "Archive access outage resolved",
        "title_ja": "大分大学「大分高商・経専コレクション」閲覧停止（※復旧済）",
        "title_orig_clean": "Oita University collection access interruption (resolved)",
        "summary_ja": "大分大学経済学部教育支援資料室コレクションの一時閲覧停止と復旧のお知らせ（運用・サービス情報）。",
        "summary_en": "Service notice confirming temporary access interruption and restoration for Oita University's archival collection.",
    },
    "jacar-news:2748": {
        "about_ja": "福田康夫元首相の追悼掲載",
        "about_en": "Memorial notice (Yasuo Fukuda)",
        "title_ja": "福田康夫元内閣総理大臣を偲んで",
        "title_orig_clean": "In remembrance of former Prime Minister Yasuo Fukuda",
        "summary_ja": "JACAR掲載の追悼記事（新規史料公開ではなく機関ニュース）。",
        "summary_en": "JACAR memorial post regarding former Prime Minister Yasuo Fukuda (institutional news, not a record release).",
    },
    "jacar-news:2736": {
        "about_ja": "JACAR検索機能の改修案内",
        "about_en": "JACAR search feature update",
        "title_ja": "アジ歴データベース 検索機能の改善について",
        "title_orig_clean": "Search feature improvements on the JACAR database",
        "summary_ja": "アジア歴史資料センターのデータベース検索UI・機能改善に関する案内。",
        "summary_en": "Announcement of search functionality updates to the JACAR digital archive database.",
    },
    "jacar-news:2729": {
        "about_ja": "JACARオンライン講座案内",
        "about_en": "JACAR seminar notice (ended)",
        "title_ja": "アジ歴オンラインセミナー開催のお知らせ（終了済）",
        "title_orig_clean": "JACAR online seminar announcement (concluded)",
        "summary_ja": "JACAR主催オンラインセミナーの開催告知（終了済・イベント情報）。",
        "summary_en": "Past event notice for a JACAR online seminar.",
    },
    "jacar-news:2715": {
        "about_ja": "JACAR広報誌・第50号発行",
        "about_en": "JACAR Newsletter No. 50",
        "title_ja": "アジ歴ニューズレター第50号発行（2026年8月31日）",
        "title_orig_clean": "JACAR Newsletter No. 50 (August 31, 2026)",
        "summary_ja": "アジア歴史資料センターの広報ニューズレター第50号の発行案内。",
        "summary_en": "Publication notice for JACAR Newsletter issue No. 50.",
    },
    "jacar-news:2694": {
        "about_ja": "昭和100年展「日本とアジア」",
        "about_en": "Online exhibit: Postwar Asia",
        "title_ja": "昭和100年ネット特別展 第2回「日本とアジア諸国の“戦後”」",
        "title_orig_clean": "Special online exhibit: Japan and Asian countries in the postwar era",
        "summary_ja": "JACAR公開のオンライン特別展。戦後日本とアジア諸国の関係史をデジタル史料で紹介。",
        "summary_en": "Digital exhibition by JACAR exploring postwar relations between Japan and neighboring Asian nations.",
    },
    "jacar-news:2689": {
        "about_ja": "多言語ブラウザ翻訳の案内",
        "about_en": "Multilingual browsing guide",
        "title_ja": "ブラウザの翻訳機能での多言語閲覧について",
        "title_orig_clean": "Guide to viewing JACAR with browser translation",
        "summary_ja": "JACARサイトを海外研究者等がブラウザ翻訳機能で利用する際の案内。",
        "summary_en": "Usage note explaining how to browse JACAR in multiple languages via browser translation tools.",
    },
    "jacar-news:2683": {
        "about_ja": "返還映画コレクション上映",
        "about_en": "Returned film collection event",
        "title_ja": "国立映画アーカイブ主催「返還映画コレクション(4)」開催",
        "title_orig_clean": "National Film Archive screening: Returned Film Collection (4)",
        "summary_ja": "JACAR協力の映画資料上映企画に関する案内。",
        "summary_en": "Event announcement for a screening series featuring repatriated historical films.",
    },
    "jacar-news:2680": {
        "about_ja": "インドネシア代表団の訪問",
        "about_en": "Indonesian delegation visit",
        "title_ja": "インドネシア外務省代表団が国立公文書館を訪問",
        "title_orig_clean": "Indonesian Foreign Ministry delegation visits National Archives of Japan",
        "summary_ja": "インドネシア外務省情報・広報総局長らの国立公文書館訪問報告（国際交流ニュース）。",
        "summary_en": "Visit report of an Indonesian Foreign Ministry delegation to the National Archives of Japan.",
    },
    "naj:a08cd233050a": {
        "about_ja": "国立公文書館・所蔵目録入口",
        "about_en": "NAJ catalogue portal",
        "title_ja": "国立公文書館 デジタルアーカイブ（所蔵資料目録）",
        "title_orig_clean": "National Archives of Japan Digital Archive (Catalogue)",
        "summary_ja": "国立公文書館の所蔵資料目録・デジタル画像検索ポータル。新規公開分の確認入口。",
        "summary_en": "Portal to the National Archives of Japan holdings catalogue and digital images.",
    },
    "naj:96f9a321cdce": {
        "about_ja": "国立公文書館・電子アーカイブ",
        "about_en": "NAJ digital archive portal",
        "title_ja": "国立公文書館 デジタルアーカイブ（トップ）",
        "title_orig_clean": "National Archives of Japan Digital Archive (Top)",
        "summary_ja": "国立公文書館デジタルアーカイブの公式トップページ（外交以外も含む）。",
        "summary_en": "Main entrance of the National Archives of Japan digital archive service.",
    },
    "naj:1548218d3d90": {
        "about_ja": "国立公文書館・検索トップ",
        "about_en": "NAJ archive search link",
        "title_ja": "国立公文書館 デジタルアーカイブ（検索入口）",
        "title_orig_clean": "National Archives of Japan Digital Archive (Search)",
        "summary_ja": "新規デジタル画像追加ページからリンクされているデジタルアーカイブ入口。",
        "summary_en": "Digital archive link referenced from the NAJ newly digitized images page.",
    },
    # --- US NSA ---
    "nsa:2026-12-23/president-putin-yeltsins-new-year-surprise": {
        "about_ja": "1999年露・プーチン後継選定",
        "about_en": "1999 Putin-Yeltsin transition",
        "title_ja": "プーチン誕生：エリツィン「大晦日の電撃辞任」史料集（#939）",
        "title_orig_clean": "President Putin — Yeltsin's New Year Surprise (#939)",
        "summary_ja": "1999年のエリツィンからプーチンへの権力移行を巡る米露首脳電話会談・公電集。オークランドAPEC直前の会談記録を含む（既出史料との混在あり）。",
        "summary_en": "Declassified U.S. cables and memcons on Boris Yeltsin's 1999 choice of Vladimir Putin as successor (Briefing Book #939; includes previously released records).",
    },
    "nsa:chile/2026-12-09/ices-worst-worst-human-rights-abuses-armando-fernandez-larios": {
        "about_ja": "チリ軍政・人権侵害とICE",
        "about_en": "Chile junta & human rights case",
        "title_ja": "チリ軍政の人権侵害記録：アルマンド・フェルナンデス事件",
        "title_orig_clean": "ICE's 'Worst of the Worst' Human Rights Abuses: Armando Fernández Larios",
        "summary_ja": "チリ軍政期（DINA）の暗殺・人権侵害事件と米国移住・入管対応を追う機密解除史料集。",
        "summary_en": "Declassified records examining human rights abuses under Chile's military regime and U.S. immigration/legal handling of Armando Fernández Larios.",
    },
    "nsa:2026-12-04/strobe-talbott-documentary-appreciation": {
        "about_ja": "米露外交・タルボット追悼特集",
        "about_en": "Strobe Talbott & Russia diplomacy",
        "title_ja": "ストローブ・タルボット追悼：1990年代米露外交の記録特集",
        "title_orig_clean": "Strobe Talbott Documentary Appreciation",
        "summary_ja": "クリントン政権の対露外交を担ったストローブ・タルボット元国務副長官に関する回顧・関連史料特集。",
        "summary_en": "Documentary appreciation and archival retrospective honoring former Deputy Secretary of State Strobe Talbott.",
    },
    "nsa:iran/2026-11-18/iran-contra-scandal-marks-40th-anniversary": {
        "about_ja": "イラン・コントラ事件40周年",
        "about_en": "Iran-Contra 40th anniversary",
        "title_ja": "イラン・コントラ事件40周年：関連機密解除史料特集",
        "title_orig_clean": "Iran-Contra Scandal Marks 40th Anniversary",
        "summary_ja": "レーガン政権のイラン武器売却・コントラ支援スキャンダル発覚40年を振り返る機密解除文書集。",
        "summary_en": "40th-anniversary briefing book on the Reagan administration's Iran-Contra affair.",
    },
    "nsa:cuba/2026-11-17/cias-covert-playbook-cuba-amtrunk-precedent": {
        "about_ja": "CIA対キューバ秘密工作史料",
        "about_en": "CIA covert ops in Cuba",
        "title_ja": "CIAの対キューバ秘密工作：「AMTRUNK」作戦の前例",
        "title_orig_clean": "The CIA's Covert Playbook in Cuba: An 'AMTRUNK' Precedent",
        "summary_ja": "冷戦期にCIAがキューバで展開した秘密工作計画「AMTRUNK」の内部文書・分析。",
        "summary_en": "Declassified documents on the CIA's covert operations playbook in Cuba, focusing on the AMTRUNK precedent.",
    },
    "nsa:colombia/2026-11-10/naming-names-highest-level": {
        "about_ja": "コロンビア紛争・最高幹部関与",
        "about_en": "Colombia conflict accountability",
        "title_ja": "コロンビア紛争と最高幹部の名指し：米国機密解除文書",
        "title_orig_clean": "“Naming Names at the Highest Level” (Colombia)",
        "summary_ja": "コロンビア内戦・準軍事組織と政府高官の関係に関する米国の情報報告・解除文書集。",
        "summary_en": "Briefing book compiling U.S. reporting on senior-level ties to violence and paramilitary activity in Colombia.",
    },
    "nsa:cuba/2026-10-08/cubana-flight-455-act-aviation-terrorism-50-years-later": {
        "about_ja": "クバーナ航空455便爆破50年",
        "about_en": "Cubana Flight 455 bombing",
        "title_ja": "クバーナ航空455便爆破テロ50年：米情報機関の記録",
        "title_orig_clean": "Cubana Flight 455: An Act of Aviation Terrorism 50 Years Later",
        "summary_ja": "1976年のクバーナ航空機爆破事件から50年を機に編纂された米政府解除文書集。",
        "summary_en": "50th-anniversary collection of declassified U.S. documents on the 1976 bombing of Cubana Flight 455.",
    },
    "nsa:russia-programs/2026-09-22/reykjavik-summit-40-years-later": {
        "about_ja": "レイキャビク米ソ首脳会談40年",
        "about_en": "1986 Reykjavik Summit (40 yrs)",
        "title_ja": "レイキャビク米ソ首脳会談40年：核軍縮交渉の記録",
        "title_orig_clean": "The Reykjavik Summit 40 Years Later",
        "summary_ja": "1986年のレーガン・ゴルバチョフ会談（戦略核全廃議論・SDI）から40年を振り返る米ソ両側史料。",
        "summary_en": "40th-anniversary briefing book revisiting the 1986 Reagan-Gorbachev summit in Reykjavik.",
    },
    "nsa:cyber-vault-ukraine/2021-12-06/baltic-ghost-supporting-nato-cyberspace": {
        "about_ja": "NATOサイバー支援作戦文書",
        "about_en": "NATO cyberspace ops (Baltic Ghost)",
        "title_ja": "BALTIC GHOST：NATOのサイバー空間防衛支援記録",
        "title_orig_clean": "BALTIC GHOST: Supporting NATO in Cyberspace",
        "summary_ja": "バルト三国・ウクライナ情勢を巡る米軍・NATOのサイバー防衛協力（Cyber Vault）関連文書。",
        "summary_en": "NSA Cyber Vault briefing book documenting U.S. and NATO cyberspace support efforts (Baltic Ghost).",
    },
    "nsa:afghanistan/2021-09-23/newly-published-documents-cast-doubt-claims-taliban-will-give": {
        "about_ja": "アフガン・タリバンとアルカイダ",
        "about_en": "Taliban & al Qaeda ties",
        "title_ja": "タリバンとアルカイダ絶縁論への疑問：新公開アフガン文書",
        "title_orig_clean": "Newly Published Documents Cast Doubt on Claims Taliban Will Give Up al Qaeda",
        "summary_ja": "アフガニスタンにおけるタリバンとアルカイダの関係に関する米政府の機密解除記録（再掲項目）。",
        "summary_en": "Declassified U.S. records questioning whether the Taliban would sever ties with al Qaeda.",
    },
    "nsa:chile/2020-10-22/cia-chile-anatomy-assassination": {
        "about_ja": "1970年チリ・CIA工作検証",
        "about_en": "CIA & 1970 Chile covert ops",
        "title_ja": "CIAとチリ：暗殺工作の解剖（1970年シュナイダー将軍事件）",
        "title_orig_clean": "The CIA and Chile: Anatomy of an Assassination",
        "summary_ja": "1970年のチリ政権移行期にCIAが関与した工作・暗殺事件の機密解除文書集（再掲項目）。",
        "summary_en": "Declassified documentation of CIA covert operations in Chile in 1970.",
    },
    # --- US FRUS ---
    "frus:frus1981-88v16": {
        "about_ja": "南米外交（1981–88・第16巻）",
        "about_en": "South America (1981-88, Vol. XVI)",
        "title_ja": "FRUS 1981–1988 第16巻：南米",
        "title_orig_clean": "FRUS 1981–1988, Vol. XVI: South America",
        "summary_ja": "米国務省公式外交文書集（レーガン政権期・南米）。2026年9月18日公刊。",
        "summary_en": "Official U.S. State Department compilation covering U.S. policy toward South America (1981–1988).",
    },
    "frus:frus1989-92v31": {
        "about_ja": "START I核軍縮（ブッシュ父期）",
        "about_en": "START I talks (1989-91, Vol. XXXI)",
        "title_ja": "FRUS 1989–1992 第31巻：START I 交渉（1989–1991）",
        "title_orig_clean": "FRUS 1989–1992, Vol. XXXI: START I, 1989–1991",
        "summary_ja": "ブッシュ父政権期の第一次戦略兵器削減条約（START I）交渉を記録した公式外交文書集。",
        "summary_en": "Official FRUS volume documenting the George H.W. Bush administration's START I negotiations (1989–1991).",
    },
    "frus:frus1977-80v27": {
        "about_ja": "西欧外交（カーター期・第27巻）",
        "about_en": "Western Europe (1977-80, Vol. XXVII)",
        "title_ja": "FRUS 1977–1980 第27巻：西欧",
        "title_orig_clean": "FRUS 1977–1980, Vol. XXVII: Western Europe",
        "summary_ja": "カーター政権期の西欧・同盟外交をまとめた米国務省公式外交文書集。",
        "summary_en": "Official FRUS volume covering U.S. relations with Western Europe during the Carter administration.",
    },
    "frus:frus1981-88v44p1": {
        "about_ja": "米国家安全保障政策（1985–88）",
        "about_en": "U.S. Natl Security (1985-88)",
        "title_ja": "FRUS 1981–1988 第44巻第1部：国家安全保障政策（1985–1988）",
        "title_orig_clean": "FRUS 1981–1988, Vol. XLIV, Part 1: National Security Policy, 1985–1988",
        "summary_ja": "レーガン政権第2期の国家安全保障戦略・NSC決定文書を収録した公式外交文書集。",
        "summary_en": "Official FRUS volume on U.S. national security policy during the second Reagan term (1985–1988).",
    },
    "frus:frus1981-88v24": {
        "about_ja": "北アフリカ外交（1981–88）",
        "about_en": "North Africa (1981-88, Vol. XXIV)",
        "title_ja": "FRUS 1981–1988 第24巻：北アフリカ",
        "title_orig_clean": "FRUS 1981–1988, Vol. XXIV: North Africa",
        "summary_ja": "レーガン政権期のリビア・マグレブ諸国など北アフリカ政策を収録した公式外交文書集。",
        "summary_en": "Official FRUS volume on U.S. policy toward North Africa (1981–1988).",
    },
    "frus:frus1981-88v38": {
        "about_ja": "国際経済・累積債務・対外援助",
        "about_en": "Int'l Econ / Debt / Aid (1981-88)",
        "title_ja": "FRUS 1981–1988 第38巻：国際経済開発・国際債務・対外援助",
        "title_orig_clean": "FRUS 1981–1988, Vol. XXXVIII: International Economic Development; Debt; Foreign Assistance",
        "summary_ja": "1980年代の累積債務危機・IMF/世銀・対外援助政策を記録したIPE（国際政治経済）中核巻。",
        "summary_en": "Official FRUS volume covering international economic development, debt crises, and foreign assistance (1981–1988).",
    },
    "frus:frus1977-80v04": {
        "about_ja": "米国家安全保障政策（1977–80）",
        "about_en": "U.S. Natl Security (1977-80)",
        "title_ja": "FRUS 1977–1980 第4巻：国家安全保障政策",
        "title_orig_clean": "FRUS 1977–1980, Vol. IV: National Security Policy",
        "summary_ja": "カーター政権期の国家安全保障戦略・大統領指令（PD）等を収録した公式外交文書集。",
        "summary_en": "Official FRUS volume on U.S. national security policy during the Carter administration.",
    },
    "frus:frus1981-88v10": {
        "about_ja": "東欧外交（冷戦末期・第10巻）",
        "about_en": "Eastern Europe (1981-88, Vol. X)",
        "title_ja": "FRUS 1981–1988 第10巻：東欧",
        "title_orig_clean": "FRUS 1981–1988, Vol. X: Eastern Europe",
        "summary_ja": "ポーランド「連帯」運動など冷戦末期の対東欧政策をまとめた公式外交文書集。",
        "summary_en": "Official FRUS volume on U.S. policy toward Eastern Europe (1981–1988).",
    },
    "frus:frus1981-88v01": {
        "about_ja": "レーガン外交政策の基礎（第1巻）",
        "about_en": "Foundations of Reagan Policy",
        "title_ja": "FRUS 1981–1988 第1巻：外交政策の基礎",
        "title_orig_clean": "FRUS 1981–1988, Vol. I: Foundations of Foreign Policy",
        "summary_ja": "レーガン政権の外交全体方針・政権初期の基本文書を収録した公式外交文書集。",
        "summary_en": "Official FRUS volume compiling foundational policy documents of the Reagan administration.",
    },
    "frus:frus1981-88v11": {
        "about_ja": "START I核軍縮（レーガン期）",
        "about_en": "START I talks (1981-88, Vol. XI)",
        "title_ja": "FRUS 1981–1988 第11巻：START I 交渉",
        "title_orig_clean": "FRUS 1981–1988, Vol. XI: START I",
        "summary_ja": "レーガン政権期の戦略兵器削減交渉（START）を記録した公式外交文書集。",
        "summary_en": "Official FRUS volume covering START I arms control negotiations (1981–1988).",
    },
    # --- US NDC ---
    "ndc:4th-quarter-release-list-fy26.pdf": {
        "about_ja": "米NDC・FY26第4四半期目録PDF",
        "about_en": "NDC FY2026-Q4 list (PDF)",
        "title_ja": "米NDC FY2026第4四半期 機密解除公開リスト（PDF版）",
        "title_orig_clean": "NDC FY2026-Q4 Release List (PDF Format)",
        "summary_ja": "米国立機密解除センター（NDC）が2026年度第4四半期に公開処理した文書リスト（PDF）。全文デジタル有無は個別確認。",
        "summary_en": "PDF release list of records processed for opening by NARA's National Declassification Center in FY2026 Q4.",
    },
    "ndc:4th-quarter-release-list-fy-26.xlsx": {
        "about_ja": "米NDC・FY26第4四半期目録Excel",
        "about_en": "NDC FY2026-Q4 list (Excel)",
        "title_ja": "米NDC FY2026第4四半期 機密解除公開リスト（Excel版）",
        "title_orig_clean": "NDC FY2026-Q4 Release List (Excel Format)",
        "summary_ja": "米国立機密解除センター（NDC）FY2026第4四半期公開リストの表計算版（Excel）。フィルタ・横断検索に便利。",
        "summary_en": "Excel spreadsheet version of the NDC FY2026 Q4 release list for sorting and filtering.",
    },
}


def ensure_columns(conn) -> None:
    existing = {row[1] for row in conn.execute("PRAGMA table_info(records)").fetchall()}
    for col, ddl in [
        ("about_ja", "TEXT NOT NULL DEFAULT ''"),
        ("about_en", "TEXT NOT NULL DEFAULT ''"),
        ("summary_en", "TEXT NOT NULL DEFAULT ''"),
    ]:
        if col not in existing:
            conn.execute(f"ALTER TABLE records ADD COLUMN {col} {ddl}")


def apply_enrichment(db_path: Path = DEFAULT_DB_PATH) -> int:
    init_db(db_path)
    updated = 0
    with closing_conn(db_path) as conn:
        ensure_columns(conn)
        rows = conn.execute("SELECT * FROM records").fetchall()
        for r in rows:
            info = ENRICHMENT.get(r["origin_id"])
            if not info:
                continue
            title_orig = info.get("title_orig_clean", r["title_orig"])
            title_ja = info.get("title_ja", r["title_ja"])
            summary_ja = info.get("summary_ja", r["summary_ja"])
            summary_en = info.get("summary_en", "")
            about_ja = info.get("about_ja", "")
            about_en = info.get("about_en", "")
            blob = normalize_text(
                " ".join([
                    r["origin_id"],
                    title_orig,
                    title_ja,
                    about_ja,
                    about_en,
                    summary_ja,
                    summary_en,
                    r["release_kind"],
                    r["record_date"] or "",
                    r["event_date"] or "",
                ])
            )
            conn.execute(
                """
                UPDATE records SET
                    title_orig = ?,
                    title_ja = ?,
                    summary_ja = ?,
                    summary_en = ?,
                    about_ja = ?,
                    about_en = ?,
                    search_blob = ?
                WHERE id = ?
                """,
                (title_orig, title_ja, summary_ja, summary_en, about_ja, about_en, blob, r["id"]),
            )
            updated += 1
        conn.commit()
    return updated


def export_dist(db_path: Path = DEFAULT_DB_PATH) -> None:
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    (DIST_DIR / "data").mkdir(parents=True, exist_ok=True)
    for name in ("index.html", "style.css", "calendar.js", "app.js", "digitization.json", "notices.json"):
        shutil.copy2(STATIC_DIR / name, DIST_DIR / name)

    with closing_conn(db_path) as conn:
        rec_ids = [
            r[0]
            for r in conn.execute(
                "SELECT id FROM records ORDER BY COALESCE(event_date, '') DESC, first_seen_at DESC, id DESC"
            ).fetchall()
        ]
        records = [get_record_detail(conn, rid) for rid in rec_ids]
        records = [r for r in records if r is not None]
        for r in records:
            r.pop("search_blob", None)
        sources = [
            dict(r)
            for r in conn.execute(
                """
                SELECT s.*, (SELECT COUNT(*) FROM records r WHERE r.source_id = s.id) AS record_count
                FROM sources s
                ORDER BY s.priority ASC, s.country ASC, s.id ASC
                """
            ).fetchall()
        ]
        checks = [
            dict(r)
            for r in conn.execute(
                """
                SELECT c.*, s.name_ja, s.name_orig
                FROM checks c
                JOIN sources s ON s.id = c.source_id
                ORDER BY c.id DESC
                LIMIT 25
                """
            ).fetchall()
        ]
        by_country = dict(
            conn.execute("SELECT source_country, COUNT(*) FROM records GROUP BY source_country").fetchall()
        )
        summary = {
            "total_records": len(records),
            "by_country": by_country,
            "ok_sources": sum(1 for s in sources if s["last_status"] == "ok"),
            "error_sources": sum(1 for s in sources if s["last_status"] == "error"),
            "manual_sources": sum(1 for s in sources if s["last_status"] == "blocked_manual"),
            "exported_at": utc_now_iso(),
        }

    snapshot = {
        "summary": summary,
        "sources": sources,
        "checks": checks,
        "records": records,
    }
    (DIST_DIR / "data" / "snapshot.json").write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (DIST_DIR / "_headers").write_text(
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  X-Frame-Options: DENY\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  Permissions-Policy: camera=(), microphone=(), geolocation=()\n"
        "  Content-Security-Policy: default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; img-src 'self' data:; connect-src 'self' https://raw.githubusercontent.com/ACHIINA/diplomatic-archives-feed/notice-data/notices.json; object-src 'none'; base-uri 'self'; frame-ancestors 'none'\n",
        encoding="utf-8",
    )
    print(f"Exported {len(records)} records and {len(sources)} sources to {DIST_DIR / 'data' / 'snapshot.json'}")


if __name__ == "__main__":
    n = apply_enrichment()
    print(f"Enriched {n} records with JA/EN topic notes.")
    export_dist()
