"""PRA notices checked against the NARA letters and their attachments, 2026-12-26."""
from __future__ import annotations

# Directory, letter code, proposed opening, JA/EN title and attachment summary.
LETTERS = [
    ("clinton", "plwjc-2026-126", "2026-12-28",
     "クリントン大統領の1995年の写真とノルマンディー上陸50周年の映像",
     "Clinton · White House photos and the D-Day anniversary",
     "1995年のホワイトハウス写真の一部と、1994年6月のフランスでの記念行事を記録した映像テープ21本。",
     "Selected White House photographs from 1995 and 21 videotapes of the June 1994 commemorations in France."),
    ("bidenvp", "pabvp-2026-119", "2026-12-28",
     "バイデン副大統領のウクライナ議会演説草稿と電子メール",
     "Biden · Ukrainian parliament speech drafts and vice presidential emails",
     "2015年12月9日の演説に関する草稿、訪問日程、説明資料など。演説関係は558ページの全面開示と8ページの部分開示を予告。",
     "Drafts and briefing materials for the 9 December 2015 address. The speech file includes 558 pages proposed for full release and eight for partial release."),
    ("cheney", "pacvp-2026-120", "2026-12-29",
     "チェイニー副大統領の報道対応とFRB理事就任式",
     "Cheney · Press remarks and a Federal Reserve swearing-in",
     "2005年12月の発言音声、2006年2月のケビン・ウォーシュFRB理事就任式の写真38点、報道記事を含むメールなど。",
     "Audio of December 2005 remarks, 38 photos of Kevin Warsh taking office in February 2006 and emails with news coverage."),
    ("bidenvp", "pabvp-2027-003", "2027-01-27",
     "バイデン副大統領の電子メールと日程調整",
     "Biden · Vice presidential correspondence and scheduling",
     "2014〜2016年の連絡、日程、記事、メモを含むメール。14通の全面開示と24通の部分開示を予告。",
     "Scheduling, articles and memos from 2014–2016. Fourteen emails proposed for full release and 24 for partial release."),
    ("cheney", "pacvp-2027-002", "2027-01-27",
     "チェイニー副大統領の専用機搭乗記録",
     "Cheney · Air Force Two passenger manifest",
     "2004年1月13日の米国太平洋岸北西部訪問時の搭乗者名簿に関するメール1通の部分開示。",
     "Partial release of one email concerning flight manifests for the Pacific Northwest visit on 13 January 2004."),
    ("obama", "plbho-2027-007", "2027-02-09",
     "オバマ政権の宇宙政策、医療政策、基地訪問",
     "Obama · Space policy, healthcare and military visits",
     "NASAや宇宙探査をめぐる議会・市民との書簡、医療政策会合、エルメンドルフ空軍基地やペンサコーラ海軍基地での写真など。",
     "Congressional and public correspondence about NASA, a healthcare meeting and photographs from Elmendorf and Pensacola."),
    ("bidenvp", "pabvp-2027-010", "2027-02-23",
     "バイデン副大統領のメールとベン・ハリスとの写真",
     "Biden · Emails and photographs with Ben Harris",
     "日程やメモなどを含む電子メール28通と写真19点の全面開示、メール17通の部分開示を予告。",
     "The notice proposes full release of 28 emails and 19 photos, plus partial release of 17 emails."),
    ("obama", "plbho-2027-012", "2027-03-01",
     "オバマ大統領のカナダ訪問と景気回復をめぐる会見",
     "Obama · Canada visit and economic recovery press conference",
     "2016年6月29日のカナダ訪問写真3,134点、2009年1月28日の記者会見映像など。",
     "Includes 3,134 photographs of the 29 June 2016 Canada visit and footage of the 28 January 2009 press conference."),
    ("bidenvp", "pabvp-2027-015", "2027-03-22",
     "バイデン副大統領のメールとKindle書籍の遠隔削除問題",
     "Biden · Vice presidential emails and Kindle book deletions",
     "2009年にAmazonが購入済みのオーウェル作品を遠隔削除した問題に関する副大統領府の連絡や報道資料など。",
     "Includes communications and press coverage concerning the 2009 remote deletion of purchased Orwell books from Kindle devices."),
]


def notice(folder, code, day, ja, en, note_ja, note_en):
    number = code.split("-", 1)[1]
    return {
        "source_id": "us-ndc", "source_country": "US", "origin_id": "nara-pra:" + code,
        "title_orig": f"{en} (PA {number})", "title_ja": f"{ja}（PA {number}）",
        "summary_ja": note_ja, "summary_en": note_en,
        "url": f"https://www.archives.gov/files/foia/pra-notifications/pdf/{folder}/rn-{code}.pdf",
        "subject_countries": ["US"], "topics": ["PRA予告"],
        "release_kind": "公開予定", "access_status": "公開予定（未確認）",
        "review_status": "needs_check", "event_date": day, "event_date_precision": "day",
        "event_note": "NARA公開意向通知の日付。延長・特権主張による変更の可能性あり。",
    }


PRA_NOTICES = [notice(*row) for row in LETTERS]
