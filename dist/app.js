const I18N = {
  ja: {
    pageTitle: "外交史料公開速報",
    brandTitle: "外交史料公開速報",
    brandScope: "日米英・韓豪独瑞",
    tabRecords: "史料一覧",
    tabUpcoming: "公開予定",
    calView: "カレンダー", calList: "一覧", calToday: "今日",
    tabDigitization: "電子化状況",
    digTitle: "米国大統領図書館のオンライン公開率",
    digSort: "並び順", digOrder: "年代順", digByPages: "推定ページ数順",
    digByScans: "公開スキャン数順", digByRate: "公開率順",
    digScale: "棒の右端", digMax: "最高公開率",
    digCombined: "全体の公開率", digUnit: "館", digPages: "推定ページ数", digScans: "公開スキャン数",
    digRetrieved: "取得日", digSource: "米国国立公文書館（NARA）館別一覧",
    digLibrary: "図書館（在任年）", digRate: "公開率",
    digFormula: "全体の公開率 ＝ 公開スキャン数の合計 ÷ 推定ページ数の合計 × 100",
    digNote: "フーヴァーからオバマまでの文書資料を対象に、所蔵量を1立方フィートあたり2,500ページで推計。各館の独自サイトなどで公開中でも、NARA目録に未掲載の画像は除きます。",
    digMethod: "推計方法", digData: "集計データ（JSON）",
    digLoading: "館別データを読み込み中…", digError: "館別データを読み込めませんでした。", digRetry: "再試行",
    tabSources: "巡回状況",
    upcomingNote: "公式予告と年次公開の見込みを掲載しています。米国の通知書にある公開予定日は延長などで変更される場合があります。審査情報と予定日を過ぎた未確認分は件数に含みません。",
    copyFontes: "Fontes用JSONコピー",
    copiedFontes: "Scan Pending JSONをコピー済",
    digOnline: "全文オンライン",
    digPartial: "一部・条件付",
    digOffline: "館内・目録",
    digPlanned: "予定",
    syncBtn: "再巡回",
    syncing: "巡回中…",
    staticSnapshotNote: "史料一覧の出力日時　{date}",
    all: "全て",
    US: "米国",
    GB: "英国",
    JP: "日本",
    KR: "韓国",
    AU: "豪州",
    DE: "ドイツ",
    CH: "スイス",
    RU: "ロシア",
    CN: "中国",
    searchPlaceholder: "検索：原題・日本語題・内容・原典ID（/ キーで移動）",
    viewList: "リスト",
    viewTable: "台帳",
    allSources: "すべての機関",
    allKinds: "すべての公開種別",
    allReviews: "すべての確認状態",
    reset: "条件をクリア",
    countSuffix: " 件",
    unknownDate: "日付不明",
    undatedGroup: "公開日未確認",
    emptyDetailTitle: "史料を選択してください",
    emptyDetailDesc: "左の一覧から項目をクリックすると、何についての史料か・原題・原典ID・公開履歴・公式リンクをここに表示します。",
    emptyDetailHint: "ショートカット：<code>/</code> 検索　<code>j</code> / <code>k</code> または <code>↑</code> / <code>↓</code> 選択移動",
    openSource: "原典ページを開く →",
    copyId: "原典IDをコピー",
    copied: "コピー済",
    secAbout: "何についての史料か",
    secMeta: "基本書誌",
    secSummary: "概要",
    secHistory: "公開・更新履歴",
    secReview: "確認ステータス",
    noSummary: "まだ要旨が入力されていません。原典確認後に追記する運用を想定しています。",
    lblInstitution: "所蔵機関",
    lblOriginId: "原典ID",
    lblEventDate: "公開イベント日",
    lblRecordDate: "史料作成時期",
    lblAccess: "閲覧状態",
    lblSubjects: "対象国・地域",
    lblTerms: "利用条件メモ",
    lblPrecision: "精度",
    lblUnrecorded: "未記録",
    lblUnclassified: "未分類",
    lblConfirmed: "確認",
    btnSave: "更新",
    saved: "保存しました",
    savedLocal: "ブラウザ内に保存しました（静的モード）",
    close: "閉じる",
    noMatches: "条件に一致する史料はありません。フィルターを緩めて再検索してください。",
    sourcesNote: "自動取得に失敗した機関は前回成功データを保持したまま「エラー」と表示します。取得不能を「新着なし」として扱うことはありません。",
    checkHeading: "直近の巡回ログ",
    statusOk: "取得正常",
    statusManual: "手動確認（自動再試行停止）",
    statusErr: "エラー（前回保持）",
    statusNever: "未実行",
    logOk: "成功",
    logManual: "手動確認",
    logErr: "失敗",
    errBadgePrefix: "エラー ",
    manualBadgePrefix: "手動 ",
    statRecords: "件 登録済",
    statOkSources: "正常稼働 ",
    statManualSources: "手動確認 ",
    statErrSources: "取得エラー ",
    statInstSuffix: "機関",
    ledgerHeaders: ["公開日", "国", "タイトル / 何についてか / 原典ID", "機関", "種別", "状態"],
    checkHeaders: ["完了時刻 (UTC)", "機関", "結果", "HTTP", "取得", "新規", "更新", "備考"],
    review: { pending: "未確認", approved: "確認済", needs_check: "要手動確認" },
    releaseKind: {
      "原本閲覧公開": "原本閲覧公開",
      "新規電子化": "新規電子化",
      "編集史料集公刊": "編集史料集公刊",
      "公開予定": "公開予定",
      "既刊更新": "既刊更新",
      "公開状態未確認": "公開状態未確認",
    },
    accessLabel: (v) => v,
  },
  en: {
    pageTitle: "Diplomatic Archives Feed",
    brandTitle: "Diplomatic Archives Feed",
    brandScope: "US · UK · JP · KR · AU · DE · CH",
    tabRecords: "Releases",
    tabUpcoming: "Upcoming",
    calView: "Calendar", calList: "List", calToday: "Today",
    tabDigitization: "Digitization",
    digTitle: "U.S. presidential libraries · Online coverage",
    digSort: "Sort by", digOrder: "Chronology", digByPages: "Estimated pages",
    digByScans: "Online scans", digByRate: "Online share",
    digScale: "Bar maximum", digMax: "Highest share",
    digCombined: "Online share", digUnit: " libraries", digPages: "Estimated pages", digScans: "Online scans",
    digRetrieved: "Retrieved", digSource: "NARA library list",
    digLibrary: "Library (term)", digRate: "Online share",
    digFormula: "Online share = total online scans ÷ total estimated pages × 100",
    digNote: "Textual records from Hoover through Obama. NARA estimates 2,500 pages per cubic foot. Only scans in the National Archives Catalog count. Images available on separate library sites may be missing.",
    digMethod: "Methodology", digData: "Source data (JSON)",
    digLoading: "Loading library data…", digError: "Could not load library data.", digRetry: "Retry",
    tabSources: "Sources",
    upcomingNote: "Official notices and annual estimates. U.S. release dates may change. Counts exclude undated items and unconfirmed past dates.",
    copyFontes: "Copy for Fontes",
    copiedFontes: "Copied Scan Pending JSON",
    digOnline: "Online full",
    digPartial: "Partial / restricted",
    digOffline: "Onsite / list",
    digPlanned: "Scheduled",
    syncBtn: "Refresh",
    syncing: "Syncing…",
    staticSnapshotNote: "Catalog exported on {date}",
    all: "All",
    US: "US",
    GB: "UK",
    JP: "JP",
    KR: "KR",
    AU: "AU",
    DE: "DE",
    CH: "CH",
    RU: "Russia",
    CN: "China",
    searchPlaceholder: "Search title, topic, or origin ID (/ to focus)",
    viewList: "List",
    viewTable: "Table",
    allSources: "All institutions",
    allKinds: "All release types",
    allReviews: "All statuses",
    reset: "Clear filters",
    countSuffix: " items",
    unknownDate: "Unknown",
    undatedGroup: "Release date pending",
    emptyDetailTitle: "Select a record",
    emptyDetailDesc: "Click any entry on the left to inspect its topic note, original title, reference ID, release history, and official link.",
    emptyDetailHint: "Shortcuts: <code>/</code> search　<code>j</code> / <code>k</code> or <code>↑</code> / <code>↓</code> navigate",
    openSource: "Open official source →",
    copyId: "Copy ref ID",
    copied: "Copied",
    secAbout: "What this file is about",
    secMeta: "Metadata",
    secSummary: "Summary",
    secHistory: "Release & Update History",
    secReview: "Review Status",
    noSummary: "No summary recorded yet.",
    lblInstitution: "Institution",
    lblOriginId: "Reference ID",
    lblEventDate: "Release date",
    lblRecordDate: "Document era",
    lblAccess: "Access status",
    lblSubjects: "Subject countries",
    lblTerms: "Terms / robots note",
    lblPrecision: "precision",
    lblUnrecorded: "Unrecorded",
    lblUnclassified: "Unclassified",
    lblConfirmed: "Checked",
    btnSave: "Update",
    saved: "Saved",
    savedLocal: "Saved in browser (static mode)",
    close: "Close",
    noMatches: "No records match the current filters.",
    sourcesNote: "Failed sources preserve previously fetched records and are explicitly marked as errors rather than 'no updates'.",
    checkHeading: "Recent Crawl Logs",
    statusOk: "OK",
    statusManual: "Manual (auto-fetch paused)",
    statusErr: "Error (kept previous)",
    statusNever: "Never run",
    logOk: "OK",
    logManual: "Manual",
    logErr: "Error",
    errBadgePrefix: "Err ",
    manualBadgePrefix: "Manual ",
    statRecords: " records",
    statOkSources: "OK: ",
    statManualSources: "Manual: ",
    statErrSources: "Errors: ",
    statInstSuffix: "",
    ledgerHeaders: ["Date", "Country", "Title / Topic / Ref ID", "Institution", "Type", "Status"],
    checkHeaders: ["Finished (UTC)", "Institution", "Status", "HTTP", "Items", "New", "Events", "Note"],
    review: { pending: "Pending", approved: "Verified", needs_check: "Manual check" },
    releaseKind: {
      "原本閲覧公開": "Original opened",
      "新規電子化": "Newly digitized",
      "編集史料集公刊": "Edited volume",
      "公開予定": "Upcoming notice",
      "既刊更新": "Update / notice",
      "公開状態未確認": "Unverified",
    },
    accessLabel: (v) => {
      const map = {
        "全文オンライン": "Full text online",
        "館内閲覧中心（デジタル有無は個別確認）": "Reading room (check digital status)",
        "目録公開（全文有無は個別確認）": "Catalogue list (check full text)",
        "全文オンライン（対象資料による）": "Online (varies by collection)",
        "全文オンライン（一部制限あり）": "Online (some restrictions)",
        "公開データセット／一部購読制限あり": "Dataset / partial subscription",
        "概要PDF・個票アクセス要手動確認": "Summary PDF (manual verification)",
      };
      return map[v] || v;
    },
  },
};

const KIND_KEYS = ["原本閲覧公開", "新規電子化", "編集史料集公刊", "公開予定", "既刊更新", "公開状態未確認"];

const state = {
  lang: localStorage.getItem("daf_lang") === "en" ? "en" : "ja",
  country: "",
  source_id: "",
  release_kind: "",
  review_status: "",
  q: "",
  view: "list",
  selectedId: null,
  records: [],
  allRecords: [],
  sources: [],
  checks: [],
  summary: { total_records: 0, by_country: {}, ok_sources: 0, error_sources: 0 },
  staticMode: false,
  exportedAt: null,
};

function t() { return I18N[state.lang]; }

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

function safeHref(url) {
  const raw = String(url ?? "").trim();
  if (/^https?:\/\//i.test(raw)) return esc(raw);
  return "#";
}

function norm(value) {
  return String(value ?? "").normalize("NFKC").toLowerCase().trim();
}

function fmtDate(val, fallback) {
  return val ? esc(val) : (fallback || t().unknownDate);
}

function monthKey(dateStr) {
  if (!dateStr || dateStr.length < 7) return t().undatedGroup;
  const [y, m] = dateStr.split("-");
  if (state.lang === "en") {
    const names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    return `${names[Number(m) - 1] || m} ${y}`;
  }
  return `${y}年${Number(m)}月`;
}

function displayTitle(r) {
  return state.lang === "en" ? (r.title_orig || r.title_ja) : (r.title_ja || r.title_orig);
}

function displaySubTitle(r) {
  const main = displayTitle(r);
  const alt = state.lang === "en" ? r.title_ja : r.title_orig;
  return (alt && alt !== main) ? alt : "";
}

function displayAbout(r) {
  return state.lang === "en" ? (r.about_en || r.about_ja || "") : (r.about_ja || r.about_en || "");
}

function displaySummary(r) {
  return state.lang === "en" ? (r.summary_en || r.summary_ja || "") : (r.summary_ja || r.summary_en || "");
}

function displaySourceName(obj) {
  return state.lang === "en" ? (obj.source_name_orig || obj.name_orig || obj.source_name_ja || obj.name_ja) : (obj.source_name_ja || obj.name_ja);
}

function reviewBadge(status) {
  const cls = status === "approved" ? "badge-ok" : status === "needs_check" ? "badge-warn" : "";
  return `<span class="badge ${cls}">${esc(t().review[status] || status)}</span>`;
}

function countryBadge(code) {
  const cls = ["US", "GB", "JP", "KR", "AU", "DE", "CH"].includes(code) ? `badge-${code}` : "";
  return `<span class="badge ${cls}">${esc(t()[code] || code)}</span>`;
}

function kindLabel(k) {
  return t().releaseKind[k] || k;
}

function digitalBadge(r) {
  const tr = t();
  if (r.release_kind === "公開予定") {
    return `<span class="badge badge-warn">${esc(tr.digPlanned)}</span>`;
  }
  const a = String(r.access_status || "");
  if (a.includes("全文オンライン") && !a.includes("一部制限") && !a.includes("対象資料による")) {
    return `<span class="badge badge-ok">${esc(tr.digOnline)}</span>`;
  }
  if (a.includes("一部") || a.includes("対象資料による") || a.includes("個別確認")) {
    return `<span class="badge">${esc(tr.digPartial)}</span>`;
  }
  return `<span class="badge">${esc(tr.digOffline)}</span>`;
}

async function fetchJson(url, opts) {
  const res = await fetch(url, opts);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

async function loadInitialData() {
  // Try local live API first; fall back seamlessly to static snapshot JSON (Cloudflare Pages).
  try {
    const [sum, src, rec] = await Promise.all([
      fetchJson("/api/summary"),
      fetchJson("/api/sources"),
      fetchJson("/api/records?limit=500"),
    ]);
    state.staticMode = false;
    state.summary = sum;
    state.sources = src.sources || [];
    state.checks = src.checks || [];
    state.allRecords = rec.records || [];
  } catch {
    const snap = await fetchJson("./data/snapshot.json");
    state.staticMode = true;
    state.summary = snap.summary || {};
    state.sources = snap.sources || [];
    state.checks = snap.checks || [];
    state.allRecords = snap.records || [];
    state.exportedAt = (snap.summary && snap.summary.exported_at) || "";
    // Restore local review overrides if any
    const overrides = JSON.parse(localStorage.getItem("daf_review_overrides") || "{}");
    for (const r of state.allRecords) {
      if (overrides[r.origin_id]) r.review_status = overrides[r.origin_id];
    }
  }
}

function applyI18nChrome() {
  const tr = t();
  document.documentElement.lang = state.lang;
  document.title = tr.pageTitle;
  document.getElementById("brandTitle").textContent = tr.brandTitle;
  document.getElementById("brandScope").textContent = tr.brandScope;
  document.getElementById("tabRecordsLabel").textContent = tr.tabRecords;
  document.getElementById("tabUpcomingLabel").textContent = tr.tabUpcoming;
  document.getElementById("tabSourcesLabel").textContent = tr.tabSources;
  document.getElementById("upcomingNote").textContent = tr.upcomingNote;
  document.getElementById("syncBtn").textContent = tr.syncBtn;
  document.getElementById("syncBtn").hidden = state.staticMode || location.hash === "#digitization";
  document.getElementById("searchInput").placeholder = tr.searchPlaceholder;
  document.getElementById("viewListBtn").textContent = tr.viewList;
  document.getElementById("viewTableBtn").textContent = tr.viewTable;
  document.getElementById("resetFilterBtn").textContent = tr.reset;
  document.getElementById("sourcesNote").textContent = tr.sourcesNote;
  document.getElementById("checkHeading").textContent = tr.checkHeading;

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.dataset.i18n;
    if (tr[key]) el.textContent = tr[key];
  });
  document.querySelectorAll(".lang-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.lang === state.lang);
  });

  document.getElementById("ledgerHeaderRow").innerHTML = tr.ledgerHeaders.map((h) => `<th>${esc(h)}</th>`).join("");
  document.getElementById("checkHeaderRow").innerHTML = tr.checkHeaders.map((h) => `<th>${esc(h)}</th>`).join("");

  const kindSel = document.getElementById("kindSelect");
  const prevKind = state.release_kind;
  kindSel.innerHTML = `<option value="">${esc(tr.allKinds)}</option>` +
    KIND_KEYS.map((k) => `<option value="${esc(k)}">${esc(kindLabel(k))}</option>`).join("");
  kindSel.value = prevKind;

  const revSel = document.getElementById("reviewSelect");
  const prevRev = state.review_status;
  revSel.innerHTML = `<option value="">${esc(tr.allReviews)}</option>` +
    ["needs_check", "pending", "approved"].map((k) => `<option value="${k}">${esc(tr.review[k])}</option>`).join("");
  revSel.value = prevRev;

  const srcSel = document.getElementById("sourceSelect");
  const prevSrc = state.source_id;
  srcSel.innerHTML = `<option value="">${esc(tr.allSources)}</option>` +
    state.sources.map((s) => `<option value="${esc(s.id)}">${esc(displaySourceName(s))}</option>`).join("");
  srcSel.value = prevSrc;

  const notice = document.getElementById("syncNotice");
  if (state.staticMode && state.exportedAt) {
    notice.hidden = false;
    notice.textContent = tr.staticSnapshotNote.replace("{date}", state.exportedAt);
  }
}

function renderSummaryAndSources() {
  const tr = t();
  const s = state.summary;
  const c = s.by_country || {};
  const releasedCount = state.allRecords.filter((r) => r.release_kind !== "公開予定").length;
  document.getElementById("tabTotalCount").textContent = releasedCount;
  document.getElementById("cnt-all").textContent = releasedCount;
  for (const code of ["US", "GB", "JP", "KR", "AU", "DE", "CH"]) {
    const el = document.getElementById(`cnt-${code}`);
    if (el) el.textContent = state.allRecords.filter((r) => r.release_kind !== "公開予定" && r.source_country === code).length;
  }
  renderUpcoming();

  const errBadge = document.getElementById("tabErrorCount");
  if (s.error_sources > 0) {
    errBadge.hidden = false;
    errBadge.className = "nav-count error";
    errBadge.textContent = `${tr.errBadgePrefix}${s.error_sources}`;
  } else if (s.manual_sources > 0) {
    errBadge.hidden = false;
    errBadge.className = "nav-count";
    errBadge.textContent = `${tr.manualBadgePrefix}${s.manual_sources}`;
  } else {
    errBadge.hidden = true;
  }

  document.getElementById("sourceSummary").innerHTML = `
    <div class="stat-chip"><strong>${s.total_records || 0}</strong>${esc(tr.statRecords)}</div>
    <div class="stat-chip">${esc(tr.statOkSources)}<strong>${s.ok_sources || 0}</strong>${esc(tr.statInstSuffix)}</div>
    <div class="stat-chip">${esc(tr.statManualSources)}<strong>${s.manual_sources || 0}</strong>${esc(tr.statInstSuffix)}</div>
    <div class="stat-chip ${s.error_sources > 0 ? "is-error" : ""}">${esc(tr.statErrSources)}<strong>${s.error_sources || 0}</strong>${esc(tr.statInstSuffix)}</div>
    <div class="stat-chip">${esc(tr.US)} <strong>${c.US || 0}</strong> / ${esc(tr.GB)} <strong>${c.GB || 0}</strong> / ${esc(tr.JP)} <strong>${c.JP || 0}</strong></div>
  `;

  document.getElementById("sourceList").innerHTML = state.sources.map((src) => {
    const isErr = src.last_status === "error";
    const isManual = src.last_status === "blocked_manual";
    const statusBadge = src.last_status === "ok"
      ? `<span class="badge badge-ok">${esc(tr.statusOk)}</span>`
      : isManual
      ? `<span class="badge badge-warn">${esc(tr.statusManual)}</span>`
      : isErr
      ? `<span class="badge badge-err">${esc(tr.statusErr)}</span>`
      : `<span class="badge">${esc(tr.statusNever)}</span>`;
    return `
      <article class="source-card ${isErr ? "has-error" : ""}">
        <div class="detail-badges" style="margin-bottom:0">
          ${countryBadge(src.country)}
          <span class="badge">P${esc(src.priority)}</span>
          ${statusBadge}
        </div>
        <h3>${esc(displaySourceName(src))}</h3>
        <p>${esc(src.method)} ／ ${esc(src.cadence)} ／ <strong>${src.record_count}</strong></p>
        <p>HTTP: ${fmtDate(src.last_http_status, "-")} ／ ${fmtDate(src.last_success_at, "-")}</p>
        <p>${esc(src.coverage_note)}</p>
        <p>${esc(src.terms_note)}</p>
        ${src.last_error ? `<p class="err-text">${esc(src.last_error)}</p>` : ""}
        <a href="${safeHref(src.official_url)}" target="_blank" rel="noopener noreferrer">${esc(tr.openSource)}</a>
      </article>
    `;
  }).join("");

  document.getElementById("checkTableBody").innerHTML = state.checks.map((ck) => `
    <tr>
      <td class="cell-mono">${esc(ck.finished_at)}</td>
      <td class="cell-nowrap">${esc(state.lang === "en" ? (ck.name_orig || ck.name_ja) : ck.name_ja)}</td>
      <td class="cell-nowrap">${ck.status === "ok" ? `<span class="badge badge-ok">${esc(tr.logOk)}</span>` : ck.status === "blocked_manual" ? `<span class="badge badge-warn">${esc(tr.logManual)}</span>` : `<span class="badge badge-err">${esc(tr.logErr)}</span>`}</td>
      <td class="cell-mono">${fmtDate(ck.http_status, "-")}</td>
      <td class="cell-mono">${ck.item_count}</td>
      <td class="cell-mono">${ck.new_count}</td>
      <td class="cell-mono">${ck.event_count}</td>
      <td>${esc(ck.error_message || "")}</td>
    </tr>
  `).join("");
}

const REPORT_URL = "https://raw.githubusercontent.com/ACHIINA/diplomatic-archives-feed/notice-data/notices.json";
let noticeReport = null;
let reportOffline = false;

async function loadNoticeReport() {
  const read = async (url) => {
    const report = await fetchJson(url, { signal: AbortSignal.timeout(8000), referrerPolicy: "no-referrer" });
    if (!report.sources || !Array.isArray(report.items) || !report.checked) throw Error("Invalid notice data");
    return report;
  };
  try {
    noticeReport = await read("./notices.json");
    renderUpcoming();
  } catch { /* The dated snapshot still contains the manually checked notices. */ }
  if (location.protocol === "https:") {
    try {
      const live = await read(REPORT_URL);
      if (!noticeReport || live.checked >= noticeReport.checked) noticeReport = live;
      else reportOffline = true;
    } catch {
      reportOffline = true;
    }
  }
  renderUpcoming();
}

function noticeKey(r) {
  const match = /^nara-pra:.*-(\d{4}-\d{3})$/.exec(r.origin_id);
  return match ? "pa:" + match[1] : r.origin_id;
}

const upcomingView = { mode: "calendar", selected: null };

function calendarLabel(row) {
  const title = displayTitle(row).replace(/^【公開予定】/, "");
  const name = state.lang === "ja"
    ? title.match(/^(.+?)(?:副大統領|大統領|政権|図書館)/)?.[1]
    : title.split(/ · | Library | PA /)[0];
  if (row.source_country === "US" && name && name.length <= 14) return name;
  return t()[row.source_country] || row.source_country;
}

function renderReleaseCalendar(scheduled, today, entry) {
  const ja = state.lang === "ja";
  const ui = upcomingView;
  const cal = ReleaseCalendar.build(scheduled, ui.selected, today);
  const lines = cal.groups.get(cal.day) || [];
  const root = document.getElementById("releaseCalendar");
  const focusDay = root.contains(document.activeElement) && document.activeElement.dataset.day;
  const fmt = options => new Intl.DateTimeFormat(ja ? "ja-JP" : "en-US", { ...options, timeZone: "UTC" });
  const fullDate = fmt({ dateStyle: "full" });
  const shortDate = fmt({ month: "short", day: "numeric", weekday: "short" });
  const count = n => ja ? n + "件" : n + (n === 1 ? " notice" : " notices");
  const weekdays = ja ? ["日","月","火","水","木","金","土"] : ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"];
  const inMonth = d => d.startsWith(cal.month);
  const dayCell = d => {
    const items = cal.groups.get(d) || [];
    const number = Number(d.slice(-2));
    const text = fullDate.format(ReleaseCalendar.parse(d)) + " · " + count(items.length);
    const label = !inMonth(d) && number === 1 ? Number(d.slice(5,7)) + "/1" : number;
    return `<button type="button" data-day="${d}" class="cal-day${inMonth(d) ? "" : " outside"}${items.length ? " booked" : ""}"
        aria-label="${esc(text)}" aria-pressed="${d === cal.day}" tabindex="${d === cal.day ? 0 : -1}"
        ${d === today ? 'aria-current="date"' : ""}>
        <span class="day-num">${label}</span>
        ${items.length ? `<span class="cal-qty">${items.length}</span>` : ""}
        ${items.slice(0,2).map(r => `<span class="cal-tag badge-${esc(r.source_country)}" title="${esc(displayTitle(r))}">${esc(calendarLabel(r))}</span>`).join("")}
      </button>`;
  };
  document.getElementById("calMonth").textContent = monthKey(cal.day);
  document.getElementById("calCount").textContent = count(cal.count);
  root.innerHTML = `
    <div class="cal-board">
      <div class="cal-week">${weekdays.map(d => `<span>${d}</span>`).join("")}</div>
      <div class="cal-grid" role="group" aria-labelledby="calMonth">${cal.cells.map(dayCell).join("")}</div>
    </div>
    <aside class="cal-agenda" aria-labelledby="agendaDay">
      <div class="agenda-head" aria-live="polite">
        <h3 id="agendaDay">${shortDate.format(ReleaseCalendar.parse(cal.day))}</h3>
        <span>${count(lines.length)}</span>
      </div>
      <div class="agenda-jump">
        <button type="button" data-move="previous" ${cal.previous ? "" : "disabled"}>${ja ? "← 前の予定日" : "← Previous date"}</button>
        <button type="button" data-move="next" ${cal.next ? "" : "disabled"}>${ja ? "次の予定日 →" : "Next date →"}</button>
      </div>
      ${lines.map(entry).join("") || `<p class="agenda-empty">${ja ? "この日の公開予定はありません。" : "No releases scheduled for this day."}</p>`}
    </aside>`;
  function select(day, focus) {
    if (!day) return;
    ui.selected = day;
    renderReleaseCalendar(scheduled, today, entry);
    if (!focus) return;
    const target = root.querySelector(focus);
    if (target && !target.disabled) target.focus({ preventScroll: true });
    else root.querySelector('[aria-pressed="true"]').focus({ preventScroll: true });
  }
  document.getElementById("calPrev").onclick = () => select(cal.firstInMonth(-1));
  document.getElementById("calNext").onclick = () => select(cal.firstInMonth(1));
  document.getElementById("calToday").onclick = () => select(today);
  root.onclick = e => {
    const button = e.target.closest("button");
    if (!button) return;
    const { day, move } = button.dataset;
    if (day) select(day, '[aria-pressed="true"]');
    if (move) select(cal[move], `[data-move="${move}"]`);
  };
  root.onkeydown = e => {
    const day = e.target.dataset.day;
    if (!day || e.altKey || e.ctrlKey || e.metaKey) return;
    const step = { ArrowLeft: -1, ArrowRight: 1, ArrowDown: 7, ArrowUp: -7 }[e.key];
    if (step === undefined) return;
    e.preventDefault();
    select(ReleaseCalendar.shiftDay(day, step), '[aria-pressed="true"]');
  };
  if (focusDay) root.querySelector('[aria-pressed="true"]').focus({ preventScroll: true });
}

function renderUpcoming() {
  const ja = state.lang === "ja";
  const today = ReleaseCalendar.today();
  const index = new Map((noticeReport?.items || []).map(r => [noticeKey(r), r]));
  for (const r of state.allRecords) {
    const key = noticeKey(r);
    if (r.release_kind !== "公開予定") {
      index.delete(key);
      continue;
    }
    const live = index.get(key);
    // Keep curated descriptions unless a newer notice changes the target or URL.
    if (!live || (live.url === r.url && live.event_date === r.event_date)) {
      index.set(key, { ...r, kind: r.source_country === "AU" ? "estimate" : "notice" });
    }
  }
  const all = [...index.values()].sort((a, b) =>
    (a.event_date || "9999").localeCompare(b.event_date || "9999") ||
    a.origin_id.localeCompare(b.origin_id));
  const scheduled = all.filter(r => r.event_date && r.event_date >= today);
  const late = all.filter(r => r.event_date && r.event_date < today);
  const other = all.filter(r => !r.event_date);
  document.getElementById("tabUpcomingCount").textContent = scheduled.length;

  function entry(r) {
    const kind = r.kind === "estimate" ? (ja ? "年次見込み" : "Annual estimate")
      : r.kind === "review" ? (ja ? "審査情報" : "Review")
      : r.kind === "check" ? (ja ? "要確認" : "Check source")
      : (ja ? "公式予告" : "Official notice");
    const code = noticeKey(r);
    const ref = code.startsWith("pa:") ? "NARA · PA " + code.slice(3) : "";
    const heading = displayTitle(r).replace(/^【公開予定】/, "").replace(/[（(]PA \d{4}-\d{3}[）)]$/, "").trim();
    const summary = displaySummary(r);
    return `
      <article class="record-row" data-upcoming-id="${esc(code)}">
        <div class="row-date-col">
          <span class="row-date">${fmtDate(r.event_date, ja ? "日付未確定" : "Undated")}</span>
          ${countryBadge(r.source_country)}
        </div>
        <div class="row-main">
          <h3 class="row-title"><a href="${safeHref(r.url)}" target="_blank" rel="noopener noreferrer">${esc(heading)}&nbsp;↗</a></h3>
          ${summary ? `<p class="notice-summary">${esc(summary)}</p>` : ""}
          <div class="row-foot">
            <span class="badge ${r.kind === "notice" ? "badge-ok" : "badge-warn"}">${kind}</span>
            <span>${esc(ref || displaySourceName(r) || "")}</span>
          </div>
        </div>
      </article>`;
  }
  const section = (rows, label) => rows.length
    ? `<section><h2 class="sub-heading">${label}（${rows.length}）</h2>${rows.map(entry).join("")}</section>` : "";
  const list = document.getElementById("upcomingList");
  const calendar = upcomingView.mode === "calendar";
  document.getElementById("calNavigation").hidden = !calendar;
  const heading = document.getElementById("listHeading");
  heading.classList.toggle("compact-only", calendar);
  heading.textContent = ja ? "全" + scheduled.length + "件" : scheduled.length + " scheduled";
  document.getElementById("releaseCalendar").hidden = !calendar;
  document.getElementById("calPrev").setAttribute("aria-label", ja ? "前の月" : "Previous month");
  document.getElementById("calNext").setAttribute("aria-label", ja ? "次の月" : "Next month");
  document.querySelectorAll("#releaseViews button").forEach(b => {
    b.setAttribute("aria-pressed", String(b.dataset.mode === upcomingView.mode));
  });
  if (calendar) renderReleaseCalendar(scheduled, today, entry);
  else document.getElementById("releaseCalendar").replaceChildren();
  list.innerHTML = (calendar ? "" : scheduled.map(entry).join("")) +
    section(other, ja ? "審査・日付未確定" : "Under review or undated") +
    section(late, ja ? "予定日経過・公開未確認" : "Past target date · opening unconfirmed");
  if (!calendar && !list.innerHTML) list.textContent = t().noMatches;

  const status = document.getElementById("noticeStatus");
  if (!noticeReport) {
    status.textContent = ja ? "巡回情報を取得できていません。" : "No monitoring report available.";
    return;
  }
  const sources = Object.entries(noticeReport.sources);
  const failed = sources.filter(([, s]) => s.status !== "ok").map(([key]) => t()[key]);
  const stale = reportOffline || Date.parse(today) - Date.parse(noticeReport.checked) > 2 * 86400000;
  const note = stale ? (ja ? "保存済みデータを表示" : "Showing saved data") : "";
  const issue = failed.length ? (ja ? "取得失敗・一部未確認　" : "Failed or incomplete · ") + failed.join(" · ") : "";
  const label = [ja ? "予告の巡回" : "Notice check", noticeReport.checked, issue, note].filter(Boolean).join("　");
  status.innerHTML = `<summary>${esc(label)}</summary><ul>${sources.map(([key,s]) => {
    const stateLabel = s.status === "ok" ? (ja ? "取得成功" : "Retrieved")
      : s.status === "partial" ? (ja ? "一部未確認" : "Partial")
      : (ja ? "取得失敗・前回分を保持" : "Unavailable · saved data retained");
    const last = s.success ? (ja ? "最終成功 " : "Last success ") + s.success : "";
    return `<li><a href="${safeHref(s.url)}" target="_blank" rel="noopener noreferrer">${esc(t()[key])} ↗</a>
      ${stateLabel} ${esc(last)}</li>`;
  }).join("")}</ul>`;
}

function filterRecords() {
  const tokens = norm(state.q).split(/\s+/).filter(Boolean);
  const rows = state.allRecords.filter((r) => {
    if (r.release_kind === "公開予定" && state.release_kind !== "公開予定") return false;
    if (state.country && r.source_country !== state.country) return false;
    if (state.source_id && r.source_id !== state.source_id) return false;
    if (state.release_kind && r.release_kind !== state.release_kind) return false;
    if (state.review_status && r.review_status !== state.review_status) return false;
    if (tokens.length > 0) {
      const hay = norm([
        r.origin_id, r.title_orig, r.title_ja, r.about_ja, r.about_en,
        r.summary_ja, r.summary_en, r.source_name_ja, r.source_name_orig, r.record_date, r.event_date,
      ].join(" "));
      for (const tok of tokens) {
        if (!hay.includes(tok)) return false;
      }
    }
    return true;
  });
  state.records = rows;
  document.getElementById("recordCount").textContent = `${rows.length}${t().countSuffix}`;
  const hasFilter = Boolean(state.country || state.source_id || state.release_kind || state.review_status || state.q);
  document.getElementById("resetFilterBtn").hidden = !hasFilter;
  renderRecords();

  if (rows.length > 0 && window.innerWidth > 980) {
    if (!rows.some((r) => r.id === state.selectedId)) {
      selectRecord(rows[0].id, false);
    } else {
      selectRecord(state.selectedId, false);
    }
  } else if (rows.length === 0) {
    state.selectedId = null;
    renderEmptyDetail();
  }
}

function renderEmptyDetail() {
  const tr = t();
  document.getElementById("detailContent").hidden = true;
  const empty = document.getElementById("detailEmpty");
  empty.hidden = false;
  empty.innerHTML = `
    <p class="empty-title">${esc(tr.emptyDetailTitle)}</p>
    <p class="empty-desc">${esc(tr.emptyDetailDesc)}</p>
    <p class="empty-hint">${tr.emptyDetailHint}</p>
  `;
}

function renderRecords() {
  const listEl = document.getElementById("recordList");
  const tableWrap = document.getElementById("recordTableWrap");
  const tbody = document.getElementById("recordTableBody");

  if (state.view === "table") {
    listEl.hidden = true;
    tableWrap.hidden = false;
    if (state.records.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--muted);padding:24px;">${esc(t().noMatches)}</td></tr>`;
      return;
    }
    tbody.innerHTML = state.records.map((r) => {
      const about = displayAbout(r);
      return `
        <tr data-id="${r.id}" class="${r.id === state.selectedId ? "selected" : ""}">
          <td class="cell-mono">${fmtDate(r.event_date, t().unknownDate)}</td>
          <td class="cell-nowrap">${countryBadge(r.source_country)}</td>
          <td>
            <div class="title-line">
              <strong>${esc(displayTitle(r))}</strong>
              ${about ? `<span class="about-tag">${esc(about)}</span>` : ""}
            </div>
            <span class="row-id">${esc(r.origin_id)}</span>
          </td>
          <td class="cell-nowrap">${esc(displaySourceName(r))}</td>
          <td class="cell-nowrap"><span class="badge">${esc(kindLabel(r.release_kind))}</span></td>
          <td class="cell-nowrap">${reviewBadge(r.review_status)}</td>
        </tr>
      `;
    }).join("");
    tbody.querySelectorAll("tr[data-id]").forEach((tr) => {
      tr.addEventListener("click", () => selectRecord(Number(tr.dataset.id), true));
    });
    return;
  }

  listEl.hidden = false;
  tableWrap.hidden = true;
  if (state.records.length === 0) {
    listEl.innerHTML = `<div class="list-empty">${esc(t().noMatches)}</div>`;
    return;
  }

  const groups = new Map();
  for (const r of state.records) {
    const key = monthKey(r.event_date);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(r);
  }

  let html = "";
  for (const [key, items] of groups.entries()) {
    html += `<div class="month-group">
      <div class="month-heading"><span>${esc(key)}</span><span>${items.length}${esc(t().countSuffix)}</span></div>
      ${items.map((r) => {
        const about = displayAbout(r);
        const sub = displaySubTitle(r);
        return `
          <article class="record-row ${r.id === state.selectedId ? "selected" : ""}" data-id="${r.id}">
            <div class="row-date-col">
              <span class="row-date">${fmtDate(r.event_date, t().unknownDate)}</span>
              ${countryBadge(r.source_country)}
            </div>
            <div class="row-main">
              <div class="title-line">
                <h3 class="row-title">${esc(displayTitle(r))}</h3>
                ${about ? `<span class="about-tag">${esc(about)}</span>` : ""}
              </div>
              ${sub ? `<p class="row-orig">${esc(sub)}</p>` : ""}
              <div class="row-foot">
                <span class="row-id">${esc(r.origin_id)}</span>
                <span>${esc(displaySourceName(r))}</span>
                <span class="badge">${esc(kindLabel(r.release_kind))}</span>
                ${digitalBadge(r)}
                ${reviewBadge(r.review_status)}
              </div>
            </div>
          </article>
        `;
      }).join("")}
    </div>`;
  }
  listEl.innerHTML = html;
  listEl.querySelectorAll(".record-row[data-id]").forEach((el) => {
    el.addEventListener("click", () => selectRecord(Number(el.dataset.id), true));
  });
}

async function selectRecord(id, openOnMobile) {
  const tr = t();
  state.selectedId = id;
  document.querySelectorAll("[data-id]").forEach((el) => {
    el.classList.toggle("selected", Number(el.dataset.id) === id);
  });

  let d = state.allRecords.find((r) => r.id === id);
  if (!state.staticMode) {
    try {
      d = await fetchJson(`/api/records/${id}`);
    } catch { /* fallback to cached record */ }
  }
  if (!d) return;

  const about = displayAbout(d);
  const sub = displaySubTitle(d);
  const subj = (d.subject_countries || []).map((c) => tr[c] || c).join("・") || tr.lblUnclassified;
  const eventsHtml = (d.events || []).map((e) => `
    <li>
      <strong>${esc(e.event_type)}</strong> — ${fmtDate(e.event_date)}（${esc(tr.lblPrecision)}: ${esc(e.date_precision)}）
      <div class="timeline-meta">${esc(tr.lblConfirmed)}: ${esc(e.observed_at)} ／ ${esc(e.note)}</div>
    </li>
  `).join("");

  document.getElementById("detailEmpty").hidden = true;
  const content = document.getElementById("detailContent");
  content.hidden = false;
  content.innerHTML = `
    <div class="detail-header">
      <div class="detail-badges">
        ${countryBadge(d.source_country)}
        <span class="badge">${esc(kindLabel(d.release_kind))}</span>
        ${reviewBadge(d.review_status)}
        <button id="closeDetailMobile" class="btn detail-close-mobile" type="button">${esc(tr.close)}</button>
      </div>
      <h2 class="detail-title">${esc(displayTitle(d))}</h2>
      ${about ? `<div style="margin-top:6px;"><span class="about-tag">${esc(tr.secAbout)}：${esc(about)}</span></div>` : ""}
      ${sub ? `<p class="detail-orig">${esc(sub)}</p>` : ""}
      <div class="detail-actions">
        <a class="btn btn-primary" href="${safeHref(d.url)}" target="_blank" rel="noopener noreferrer">${esc(tr.openSource)}</a>
        <button id="copyIdBtn" class="btn btn-outline" type="button">${esc(tr.copyId)}</button>
        <button id="copyFontesBtn" class="btn btn-outline" type="button">${esc(tr.copyFontes)}</button>
      </div>
    </div>

    <div class="detail-section">
      <h3>${esc(tr.secSummary)}</h3>
      <div class="summary-box">${esc(displaySummary(d) || tr.noSummary)}</div>
    </div>

    <div class="detail-section">
      <h3>${esc(tr.secMeta)}</h3>
      <dl class="kv-grid">
        <dt>${esc(tr.lblInstitution)}</dt><dd>${esc(displaySourceName(d))}</dd>
        <dt>${esc(tr.lblOriginId)}</dt><dd><code>${esc(d.origin_id)}</code></dd>
        <dt>${esc(tr.lblEventDate)}</dt><dd>${fmtDate(d.event_date)}（${esc(tr.lblPrecision)}: ${esc(d.event_date_precision)}）</dd>
        <dt>${esc(tr.lblRecordDate)}</dt><dd>${fmtDate(d.record_date, tr.lblUnrecorded)}（${esc(tr.lblPrecision)}: ${esc(d.record_date_precision)}）</dd>
        <dt>${esc(tr.lblAccess)}</dt><dd>${esc(tr.accessLabel(d.access_status))}</dd>
        <dt>${esc(tr.lblSubjects)}</dt><dd>${esc(subj)}</dd>
        <dt>${esc(tr.lblTerms)}</dt><dd>${esc(d.source_terms_note || "-")}</dd>
      </dl>
    </div>

    <div class="detail-section">
      <h3>${esc(tr.secHistory)}（${(d.events || []).length}）</h3>
      <ul class="timeline">${eventsHtml}</ul>
    </div>

    <div class="detail-section">
      <h3>${esc(tr.secReview)}</h3>
      <div class="review-bar">
        <select id="detailReviewSelect">
          <option value="pending" ${d.review_status === "pending" ? "selected" : ""}>${esc(tr.review.pending)}</option>
          <option value="needs_check" ${d.review_status === "needs_check" ? "selected" : ""}>${esc(tr.review.needs_check)}</option>
          <option value="approved" ${d.review_status === "approved" ? "selected" : ""}>${esc(tr.review.approved)}</option>
        </select>
        <button id="saveReviewBtn" class="btn btn-outline" type="button">${esc(tr.btnSave)}</button>
        <span id="reviewSavedMsg" class="timeline-meta"></span>
      </div>
    </div>
  `;

  if (openOnMobile && window.innerWidth <= 980) {
    document.getElementById("detailPane").classList.add("mobile-open");
  }

  document.getElementById("closeDetailMobile").addEventListener("click", () => {
    document.getElementById("detailPane").classList.remove("mobile-open");
  });

  document.getElementById("copyIdBtn").addEventListener("click", async (e) => {
    try {
      await navigator.clipboard.writeText(d.origin_id);
      e.target.textContent = tr.copied;
      setTimeout(() => { e.target.textContent = tr.copyId; }, 1400);
    } catch {
      e.target.textContent = d.origin_id;
    }
  });

  document.getElementById("copyFontesBtn").addEventListener("click", async (e) => {
    const payload = JSON.stringify({
      schema: "fontes-scan-pending/v1",
      status: "scan_pending",
      origin_id: d.origin_id,
      institution: d.source_name_orig || d.source_name_ja,
      country: d.source_country,
      title: d.title_orig || d.title_ja,
      title_ja: d.title_ja || "",
      record_date: d.record_date || null,
      release_date: d.event_date || null,
      release_kind: d.release_kind,
      access_status: d.access_status,
      source_url: d.url,
    }, null, 2);
    try {
      await navigator.clipboard.writeText(payload);
      e.target.textContent = tr.copiedFontes;
      setTimeout(() => { e.target.textContent = tr.copyFontes; }, 1800);
    } catch {
      e.target.textContent = tr.copyFontes;
    }
  });

  document.getElementById("saveReviewBtn").addEventListener("click", async () => {
    const val = document.getElementById("detailReviewSelect").value;
    if (state.staticMode) {
      const overrides = JSON.parse(localStorage.getItem("daf_review_overrides") || "{}");
      overrides[d.origin_id] = val;
      localStorage.setItem("daf_review_overrides", JSON.stringify(overrides));
      d.review_status = val;
      document.getElementById("reviewSavedMsg").textContent = tr.savedLocal;
      renderRecords();
      return;
    }
    await fetchJson(`/api/records/${id}/review`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ review_status: val }),
    });
    const localRec = state.allRecords.find((r) => r.id === id);
    if (localRec) localRec.review_status = val;
    document.getElementById("reviewSavedMsg").textContent = tr.saved;
    renderRecords();
  });
}

function rerenderAll() {
  applyI18nChrome();
  renderDigitization();
  renderSummaryAndSources();
  filterRecords();
}

let digitization = null;
let digitizationFailed = false;

async function loadDigitization() {
  digitizationFailed = false;
  renderDigitization();
  try {
    const data = await fetchJson("./digitization.json");
    const rows = data.libraries;
    if (!Array.isArray(rows) || rows.length !== 14 ||
        new Set(rows.map(r => r.code)).size !== 14 ||
        !rows.every(r => Number.isSafeInteger(r.total) && r.total > 0 &&
          Number.isSafeInteger(r.scans) && r.scans >= 0)) {
      throw new Error("Incomplete library snapshot");
    }
    digitization = data;
  } catch {
    digitizationFailed = true;
  }
  renderDigitization();
}

function renderDigitization() {
  const el = document.getElementById("digResult");
  const tr = t();
  el.setAttribute("aria-busy", String(!digitization && !digitizationFailed));
  if (!digitization) {
    if (!digitizationFailed) {
      el.textContent = tr.digLoading;
      return;
    }
    el.innerHTML = `<div class="banner" role="alert">${tr.digError} <button class="btn" type="button">${tr.digRetry}</button></div>`;
    el.querySelector("button").addEventListener("click", loadDigitization);
    return;
  }
  const { libraries, source, retrieved } = digitization;
  const fmt = n => n.toLocaleString("en-US");
  const pct = r => 100 * r.scans / r.total;
  const percent = r => pct(r).toFixed(3) + "%";
  const sum = libraries.reduce((a, r) => ({
    total: a.total + r.total, scans: a.scans + r.scans
  }), { total: 0, scans: 0 });
  const sort = document.getElementById("digSort").value;
  const rows = libraries.slice().sort((a, b) => {
    if (sort === "order") return a.order - b.order;
    if (sort === "rate") return pct(b) - pct(a);
    return b[sort] - a[sort];
  });
  const relative = document.getElementById("digScale").value === "relative";
  const maxRate = Math.max(...libraries.map(pct));
  const limit = relative && maxRate ? maxRate : 100;
  const scale = limit === 100 ? "100%" : limit.toFixed(3) + "%";
  const link = (url, label) => `<a href="${safeHref(url)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>`;
  el.innerHTML = `
    <div class="dig-sheet">
      <div class="dig-summary">
        <div><span>${tr.digCombined} · ${libraries.length}${tr.digUnit}</span><strong>${percent(sum)}</strong></div>
        <div><span>${tr.digPages}</span><strong>${fmt(sum.total)}</strong></div>
        <div><span>${tr.digScans}</span><strong>${fmt(sum.scans)}</strong></div>
        <div class="dig-source"><span>${tr.digRetrieved} ${esc(retrieved)}</span>${link(source, tr.digSource)}</div>
      </div>
      <table class="dig-table" aria-label="${tr.digTitle}">
        <thead><tr>
          <th scope="col">${tr.digLibrary}</th>
          <th scope="col">${tr.digPages}</th>
          <th scope="col">${tr.digScans}</th>
          <th scope="col">${tr.digRate}</th>
          <th scope="col"><div class="dig-axis"><span>0%</span><span>${scale}</span></div></th>
        </tr></thead>
        <tbody>${rows.map(r => `
          <tr>
            <th scope="row"><span class="dig-order">${r.order}</span>${link(source + "/" + r.code, r.name)} <small>${esc(r.term)}</small></th>
            <td>${fmt(r.total)}</td>
            <td>${fmt(r.scans)}</td>
            <td class="dig-rate">${percent(r)}</td>
            <td><svg width="100%" height="7" aria-hidden="true"><rect width="${100 * pct(r) / limit}%" height="7"/></svg></td>
          </tr>`).join("")}
        </tbody>
      </table>
    </div>
    <div class="dig-method">
      <strong>${tr.digFormula}　${fmt(sum.scans)} ÷ ${fmt(sum.total)} × 100 ≈ ${percent(sum)}</strong>
      <p>${tr.digNote} ${link(source.replace(/\/list$/, ""), tr.digMethod)} · ${link("./digitization.json", tr.digData)}</p>
    </div>`;
}

function selectTab() {
  const tabs = [...document.querySelectorAll(".nav-tab")];
  const active = tabs.find(b => b.dataset.tab === location.hash.slice(1)) || tabs[0];
  tabs.forEach(b => {
    const selected = b === active;
    b.classList.toggle("active", selected);
    b.tabIndex = selected ? 0 : -1;
    b.setAttribute("aria-selected", String(selected));
    document.getElementById(b.getAttribute("aria-controls")).classList.toggle("active", selected);
  });
  document.getElementById("syncBtn").hidden = state.staticMode || active.dataset.tab === "digitization";
}

function bindTabs() {
  const tabs = [...document.querySelectorAll(".nav-tab")];
  tabs.forEach((btn, i) => {
    const name = btn.dataset.tab;
    const panel = document.getElementById("tab-" + name);
    btn.id = "nav-" + name;
    btn.setAttribute("role", "tab");
    btn.setAttribute("aria-controls", panel.id);
    panel.setAttribute("role", "tabpanel");
    panel.setAttribute("aria-labelledby", btn.id);
    btn.addEventListener("click", () => {
      if (!btn.classList.contains("active")) {
        history.pushState(null, "", "#" + name);
        selectTab();
        window.scrollTo(0, 0);
      }
    });
    btn.addEventListener("keydown", e => {
      const target = { ArrowLeft: i - 1, ArrowRight: i + 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (target === undefined) return;
      e.preventDefault();
      const next = tabs[(target + tabs.length) % tabs.length];
      next.focus();
      next.click();
    });
  });
  window.addEventListener("hashchange", selectTab);
  selectTab();
}

function bindEvents() {
  bindTabs();
  document.querySelectorAll("#releaseViews button").forEach(button => {
    button.addEventListener("click", () => {
      upcomingView.mode = button.dataset.mode;
      renderUpcoming();
    });
  });
  document.getElementById("digSort").addEventListener("change", renderDigitization);
  document.getElementById("digScale").addEventListener("change", renderDigitization);

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.lang = btn.dataset.lang;
      localStorage.setItem("daf_lang", state.lang);
      rerenderAll();
    });
  });

  document.querySelectorAll(".seg-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".seg-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.country = btn.dataset.country;
      filterRecords();
    });
  });

  document.querySelectorAll(".view-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".view-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.view = btn.dataset.view;
      renderRecords();
    });
  });

  let timer;
  document.getElementById("searchInput").addEventListener("input", (e) => {
    clearTimeout(timer);
    timer = setTimeout(() => {
      state.q = e.target.value;
      filterRecords();
    }, 120);
  });
  document.getElementById("sourceSelect").addEventListener("change", (e) => {
    state.source_id = e.target.value;
    filterRecords();
  });
  document.getElementById("kindSelect").addEventListener("change", (e) => {
    state.release_kind = e.target.value;
    filterRecords();
  });
  document.getElementById("reviewSelect").addEventListener("change", (e) => {
    state.review_status = e.target.value;
    filterRecords();
  });
  document.getElementById("resetFilterBtn").addEventListener("click", () => {
    state.country = "";
    state.source_id = "";
    state.release_kind = "";
    state.review_status = "";
    state.q = "";
    document.querySelectorAll(".seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.country === ""));
    document.getElementById("searchInput").value = "";
    document.getElementById("sourceSelect").value = "";
    document.getElementById("kindSelect").value = "";
    document.getElementById("reviewSelect").value = "";
    filterRecords();
  });

  document.getElementById("syncBtn").addEventListener("click", async (e) => {
    if (state.staticMode) return;
    const btn = e.target;
    const notice = document.getElementById("syncNotice");
    btn.disabled = true;
    btn.textContent = t().syncing;
    notice.hidden = false;
    notice.textContent = state.lang === "en" ? "Checking archive sources…" : "各情報源を確認しています…";
    try {
      const res = await fetchJson("/api/sync", { method: "POST" });
      const ok = res.results.filter((r) => r.status === "ok").length;
      const err = res.results.filter((r) => r.status === "error").length;
      const nw = res.results.reduce((a, r) => a + (r.new_count || 0), 0);
      notice.textContent = state.lang === "en"
        ? `Done: ${ok} OK / ${err} error / ${nw} new`
        : `巡回完了：正常 ${ok} 機関 ／ エラー ${err} 機関 ／ 新規 ${nw} 件`;
      await loadInitialData();
      rerenderAll();
    } catch (ex) {
      notice.textContent = `Error: ${ex.message}`;
    } finally {
      btn.disabled = false;
      btn.textContent = t().syncBtn;
    }
  });

  document.addEventListener("keydown", (e) => {
    if (!document.getElementById("tab-records").classList.contains("active")) return;
    const tag = (document.activeElement && document.activeElement.tagName) || "";
    const inInput = ["INPUT", "SELECT", "TEXTAREA"].includes(tag);
    if (e.key === "/" && !inInput) {
      e.preventDefault();
      document.getElementById("searchInput").focus();
      return;
    }
    if (e.key === "Escape") {
      document.getElementById("detailPane").classList.remove("mobile-open");
      return;
    }
    if (inInput || state.records.length === 0) return;
    if (e.key === "j" || e.key === "ArrowDown" || e.key === "k" || e.key === "ArrowUp") {
      e.preventDefault();
      const idx = state.records.findIndex((r) => r.id === state.selectedId);
      const delta = (e.key === "j" || e.key === "ArrowDown") ? 1 : -1;
      const nextIdx = Math.max(0, Math.min(state.records.length - 1, idx < 0 ? 0 : idx + delta));
      selectRecord(state.records[nextIdx].id, false);
      const rowEl = document.querySelector(`[data-id="${state.records[nextIdx].id}"]`);
      if (rowEl) rowEl.scrollIntoView({ block: "nearest" });
    }
  });
}

(async function init() {
  bindEvents();
  applyI18nChrome();
  loadDigitization();
  loadNoticeReport();
  await loadInitialData();
  rerenderAll();
})();
