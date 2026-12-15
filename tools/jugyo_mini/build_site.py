#!/usr/bin/env python3
"""じゅぎょうログ（mini・実名版）のサイトを ~/jugyo-log/site/ に組み立てる。

公開版 lesson-cockpit/（仮名・見本）をそのまま土台にして、見本データの部分だけを
mini の実データ（生徒カルテのレッスン予定＋復習ノート）に差し替える。公開版の機能はそのまま使える。
実名入りのファイルは mini の ~/jugyo-log/site/ にだけでき、GitHub には出ない。

  build_site.py           # 組み立て（server.py もノートを変えるたびに呼ぶ）
"""
import datetime as dt, json, os, re, shutil, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import karte, notes as N  # noqa: E402

SRC = N.REPO / "lesson-cockpit"
SITE = N.SITE
ACTIVE_DAYS = 120   # 直近この日数にレッスンがあるか、先の予定がある生徒を出す
ENDED_DAYS = 60
NOTES_SINCE = "2026-12-11"  # Geminiメモがオンになった日。これより前のレッスンは「作成待ち」にしない     # 先の予定が無く最後のレッスンがこれより前なら「終了」
PALETTE = ["#2563eb", "#0e9f6e", "#b8860b", "#7c3aed", "#0b2a7a", "#0284c7", "#c2410c", "#be185d",
           "#4d7c0f", "#334155", "#0f766e", "#9333ea", "#c8102e", "#5a7d00"]


def mdj(s):
    return "%d/%d" % (int(s[5:7]), int(s[8:10]))


def real_data(today):
    names, kinds, ev = karte.load()
    store = N.load()["students"]
    t = today.isoformat()
    lo = (today - dt.timedelta(days=ACTIVE_DAYS)).isoformat()
    by = {}
    for e in ev:
        by.setdefault(e["name"], []).append(e)
    pick = [n for n, es in by.items() if any(e["date"] >= lo for e in es)]
    pick += [n for n in store if n not in pick]
    studs, idx = [], {}
    # 次の予定が近い順 → 最後のレッスンが新しい順
    def order(n):
        es = by.get(n, [])
        fut = [e["date"] for e in es if e["date"] >= t]
        past = [e["date"] for e in es if e["date"] < t]
        if fut:
            return (0, int(min(fut).replace("-", "")))
        return (1, -int(max(past).replace("-", "")) if past else 0)
    for n in sorted(pick, key=order):
        es = sorted(by.get(n, []), key=lambda e: (e["date"], e["start"]))
        past = [e for e in es if e["date"] < t]
        fut = [e for e in es if e["date"] >= t]
        nts = sorted(store.get(n, {}).get("notes", []), key=lambda x: x["date"], reverse=True)
        last = nts[0] if nts else {}
        slot = Counter((dt.date.fromisoformat(e["date"]).isoweekday() % 7, e["start"], e["dur"])
                       for e in es[-10:]).most_common(1)
        s = {"name": n, "color": PALETTE[len(studs) % len(PALETTE)],
             "srcs": sorted({e["src"] for e in es}, key=["italki", "自社"].index) or ["自社"],
             "goal": "", "level": "", "works": [], "mistakes": [],
             "recent": last.get("title", ""), "homework": last.get("homework", ""),
             "words": [p["jp"] for p in last.get("phrases", [])][:6],
             "slots": [list(slot[0][0])] if slot else [],
             "from": es[0]["date"] if es else t}
        if not fut and past and past[-1]["date"] < (today - dt.timedelta(days=ENDED_DAYS)).isoformat():
            s["until"] = past[-1]["date"]
        idx[n] = len(studs)
        studs.append(s)
    events = [{"date": e["date"], "start": e["start"], "dur": e["dur"], "st": idx[e["name"]],
               "kind": e["kind"], "src": e["src"]}
              for e in ev if e["name"] in idx]
    events.sort(key=lambda e: (e["date"], e["start"]))
    # ノートタブ（Geminiメモ一覧）：ノートの状態＋直近14日でノートが無いレッスン
    memos = []
    for n, s in store.items():
        for x in s["notes"]:
            ok = x.get("status") == "ok"
            memos.append({"d": x["date"], "date": mdj(x["date"]), "name": n, "status": "done" if ok else "pending",
                          "text": ("復習ノート確認OK・" + ("生徒ページに掲載" if s.get("pub") else "リンク未発行")
                                   if ok else "Geminiメモから復習ノート下書き作成・確認待ち") + "／" + x["title"]})
    have = {(n, x["date"]) for n, s in store.items() for x in s["notes"]}
    lo14 = max((today - dt.timedelta(days=14)).isoformat(), NOTES_SINCE)
    for e in ev:
        if lo14 <= e["date"] < t and (e["name"], e["date"]) not in have and e["kind"] != 4:
            memos.append({"d": e["date"], "date": mdj(e["date"]), "name": e["name"], "status": "missing",
                          "text": "復習ノートなし（Geminiメモ未着か、メモなしのレッスン）"})
    memos.sort(key=lambda m: m["d"], reverse=True)
    return {"kinds": kinds, "students": studs, "events": events, "memos": memos, "notesSince": NOTES_SINCE}


def teacher_notes():
    out = {}
    for n, s in N.load()["students"].items():
        p = s.get("pub")
        out[n] = {"url": N.url_of(p) if p else "", "issued": p["issued"] if p else "",
                  "notes": sorted(s["notes"], key=lambda x: x["date"], reverse=True)}
    return out


def sub1(html, pat, rep, label, flags=re.S):
    new, k = re.subn(pat, lambda m: rep, html, count=1, flags=flags)
    if k != 1:
        raise SystemExit("index.html の差し替え位置が見つからない: " + label)
    return new


def transform(html):
    KARTE_DATE = karte.snapshot_date()
    html = sub1(html, r"<title>.*?</title>", "<title>じゅぎょうログ（mini・実名）</title>", "title")
    html = sub1(html, r"<meta charset=\"utf-8\">",
                '<meta charset="utf-8">\n<meta name="robots" content="noindex,nofollow,noarchive">'
                '\n<meta name="referrer" content="no-referrer">', "charset")
    html = sub1(html, r'<script src="tips-en.js"></script>',
                '<script src="real-data.js"></script>\n<script src="tips-en.js"></script>', "real-data.js")
    # 見本の生徒・予定 → 実データ（KINDS から BYDATE の手前まで）
    html = sub1(html, r"const KINDS=\[.*?\n(?=const BYDATE=)",
                "const KINDS=window.JUGYO_REAL.kinds;\n"
                "const STUDENTS=window.JUGYO_REAL.students;\n"
                "STUDENTS.forEach((s,i)=>{s.idx=i;s.srcLabel=s.srcs.join(\"＋\")});\n"
                "const EVENTS=window.JUGYO_REAL.events;\n", "STUDENTS/EVENTS")
    html = sub1(html, r"const NOTES=\[.*?\n\];\n", "const NOTES=window.JUGYO_REAL.memos;\n", "NOTES")
    html = sub1(html, r"const STATUS_LABEL=\{.*?\};",
                'const STATUS_LABEL={done:"確認OK",pending:"確認待ち",missing:"ノートなし"};', "STATUS_LABEL")
    html = sub1(html, r"<b>見本 \$\{STUDENTS\.length\}名", "<b>実名 ${STUDENTS.length}名", "stuSummary")
    html = sub1(html, r"全\$\{NOTES\.length\}件・見本", "全${NOTES.length}件", "noteCount")
    # 表示の「見本」ラベル（見つからなくても止めない）。成長グラフ等の見本の数字はそのまま見本と出る
    for a, b in [
        ("公開ページの名前と数字は仮名・見本データ。実名入りの本体はmini限定。",
         "mini限定・実名。予定は生徒カルテ（%s時点）、復習ノートはGeminiメモから。" % KARTE_DATE),
        ('<div class="appbar"><b>じゅぎょうログ</b><span>見本</span></div>',
         '<div class="appbar"><b>じゅぎょうログ</b><span>mini</span></div>'),
        ("レッスン</b>（見本）`", "レッスン</b>`"),
        ("・仮名の見本）", "）"),
        ("（全${s.count}件・見本）", "（全${s.count}件）"),
    ]:
        html = html.replace(a, b)
    return html


def build(today=None):
    today = today or dt.date.today()
    SITE.mkdir(parents=True, exist_ok=True)
    for p in SRC.iterdir():  # 公開版の部品をコピー（見本の生徒ページ・見本ノートは除く）
        if p.is_file() and p.name not in ("index.html", "review-notes-data.js"):
            shutil.copy2(p, SITE / p.name)
    (SITE / "index.html").write_text(transform((SRC / "index.html").read_text(encoding="utf-8")), encoding="utf-8")
    rd = real_data(today)
    (SITE / "real-data.js").write_text(
        "/* build_site.py が mini の実データから生成。mini 限定・GitHub に出さない */\n"
        "window.JUGYO_MINI=true;\nwindow.JUGYO_REAL=" + json.dumps(rd, ensure_ascii=False) + ";\n"
        "window.REVIEW_ARCHIVE=" + json.dumps(review_archive(), ensure_ascii=False) + ";\n", encoding="utf-8")
    write_notes_js()
    return len(rd["students"]), len(rd["events"])


def review_archive():
    """復習ノート本体（合言葉つき暗号化ページ notes/<token>/）の対応表。
    正本は mini の ~/jugyo-log/data/review-archive.json
    {"<カルテの名前>": {"token", "lessons", "latest", "latest_title"}}。
    実名と token の対応は mini 限定で、GitHub には出さない。合言葉はここに入れない。"""
    p = N.BASE / "data" / "review-archive.json"
    if not p.exists():
        return {}
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return {n: {"token": v["token"], "lessons": int(v.get("lessons", 0)),
                "latest": v.get("latest", ""), "latest_title": v.get("latest_title", "")}
            for n, v in d.items() if isinstance(v, dict) and v.get("token")}


def write_notes_js():
    (SITE / "review-notes-data.js").write_text(
        "/* build_site.py が ~/jugyo-log/data/notes.json から生成。mini 限定 */\n"
        "window.REVIEW_NOTES=" + json.dumps(teacher_notes(), ensure_ascii=False) + ";\n", encoding="utf-8")


if __name__ == "__main__":
    s, e = build()
    print("built site: %d students, %d events → %s" % (s, e, SITE))
