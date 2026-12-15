#!/usr/bin/env python3
"""Geminiメモ → 復習ノート下書き → mini のじゅぎょうログへ。（Muse VM で動く）

  1. ~/workspace/lesson-memo-db/bridge-state.json（meet_inbox_bridge.py がカレンダー時刻で生徒を決めた記録）
     からレッスン回を拾う。まだノートにしていない回だけ。
  2. Geminiメモ文書（概要・詳細・文字起こし）を Drive から書き出す。
  3. mini のカルテでメモの日時に重なるレッスンを探し、カルテ上の実名に合わせる（karte.py resolve）。
  4. claude -p（Sonnet）でノートJSONを作る。文字起こしに無いことは書かない・個人情報は載せない。
     あやしい所・外した所は check（先生だけが見る）に書く。
  5. mini で notes.py add（status=draft）→ build_site.py。生徒のページには載らない。
     ユウキが mini のじゅぎょうログで「確認OK」を押した分だけ生徒のページに載る。

  gemini_note.py                 # 直近14日の未作成分
  gemini_note.py --dry-run       # 対象の一覧だけ
  gemini_note.py --redo <通知ID>  # 作り直す（mini 側は同じ日を差し替え・下書きに戻る）
  gemini_note.py --days 30
"""
import argparse, base64, json, re, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

MEMO_DB = Path.home() / "workspace" / "lesson-memo-db"
sys.path.insert(0, str(MEMO_DB))
from collect import run_cli, DOC_LINK_RE, RateLimited  # noqa: E402
from meet_inbox_bridge import export_text, NAME_TS_RE  # noqa: E402

BRIDGE = MEMO_DB / "bridge-state.json"
STATE = MEMO_DB / "notes-state.json"
WORK = MEMO_DB / "note-work"
MINI = str(Path.home() / "workspace" / "launcher-bridge" / "mini.sh")
CLAUDE = str(Path.home() / "workspace" / "agent-tools" / "node_modules" / ".bin" / "claude")
APP = "~/jugyo-log/app"
JST = timezone(timedelta(hours=9))

PROMPT = """あなたは日本語教師ユウキ（Yuuki AnimeSensei）のアシスタントです。
下のGeminiメモ（概要・詳細・文字起こし）から、生徒 {student} さん向けの「日本語復習ノート」1枚分をJSONで作ってください。
生徒は英語話者で、ノートは生徒本人が後で見返すページに載ります（ユウキが確認してから載せます）。

# 絶対のルール
- 文字起こし・メモに実際に出てきたことだけを使う。無い内容（言っていない表現・していない間違い・宿題）を作らない。
- 個人情報は載せない：家族や友人の名前、年齢、住んでいる町より細かい場所、勤め先の名前、SNSのアカウント名、金額、健康のこと。
  必要なら「娘さん」「友達」「お母さん」のようにぼかす。生徒本人も名前は書かず you で呼ぶ。
- Geminiの聞き取りがあやしい固有名詞（バンド名・作品名・地名など）は、確信が無ければ一般的な言い方にぼかす。
- ぼかした所・外した所・聞き取りがあやしい所は check（ユウキだけが見る・日本語）に1行ずつ書く。無ければ空配列。
- 生徒のレベルに合わせる。初心者には短い文・ひらがな多め、kana には読み（ひらがな）を入れる。

# 形（このJSONだけを出力。前後に説明やコードフェンスを付けない）
{{"title":"今日のテーマ（日本語・短く）","title_en":"Theme in English",
 "phrases":[{{"jp":"レッスンで実際に使った・習った表現","kana":"ひらがなの読み","en":"English meaning"}}],
 "grammar":{{"point":"今日の文法ポイント1つ（例：〜てもらえますか）","en":"English explanation, 1-2 sentences","ex":["例文","例文"]}},
 "fixes":[{{"wrong":"生徒が実際に言った間違い","right":"正しい言い方","why":"short English reason"}}],
 "homework":"次のレッスンまでにやること（英語・1〜2文。メモの次のステップがあればそれに沿う）",
 "quiz":[{{"q":"English question","a":"日本語の答え"}}],
 "comment":"先生からのひとこと（英語・1〜2文・具体的にほめる）",
 "check":["ユウキ向けの確認メモ（日本語）"]}}
- phrases は3〜6個、fixes は文字起こしで確認できた間違いだけ0〜5個、quiz は2〜4問。
- 間違いが見つからなければ fixes は空配列にして check に「言い直しは見つからなかった」と書く。

# Geminiメモ（{date} のレッスン）
{text}
"""


def load(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def save(p, d):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(p)


def mini(script, timeout=300):
    proc = subprocess.run([MINI], input=script, capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError("mini 失敗 rc=%d %s %s" % (proc.returncode, proc.stderr[-300:], proc.stdout[-300:]))
    return proc.stdout


def doc_of(mid):
    msg = run_cli(["gmail", "+read", "--id", mid, "--format", "json"])
    m = DOC_LINK_RE.search(msg.get("body_text") or "")
    if not m:
        raise RuntimeError("メモ文書リンクなし")
    doc_id = m.group(1)
    meta = run_cli(["drive", "files", "get", "--params",
                    json.dumps({"fileId": doc_id, "fields": "id,name,webViewLink"})])
    tm = NAME_TS_RE.search(meta.get("name") or "")
    hhmm = "%s:%s" % (tm.group(4), tm.group(5)) if tm else ""
    return doc_id, meta.get("webViewLink") or "https://docs.google.com/document/d/%s/edit" % doc_id, hhmm


def make_note(student, date, text):
    body = text
    i = body.find("概要")  # 冒頭のクイックメモは概要以降と重複するので落とす
    if i > 0:
        body = body[i:]
    prompt = PROMPT.format(student=student.split()[0], date=date, text=body[:150000])
    proc = subprocess.run([CLAUDE, "-p", "--model", "sonnet"], input=prompt, capture_output=True,
                          text=True, timeout=900, cwd=str(WORK))
    out = proc.stdout.strip()
    m = re.search(r"\{.*\}", out, re.S)
    if proc.returncode != 0 or not m:
        raise RuntimeError("claude 失敗 rc=%d %s" % (proc.returncode, (proc.stderr or out)[-300:]))
    n = json.loads(m.group(0))
    for k in ("title", "title_en", "homework", "comment"):
        n[k] = str(n.get(k) or "").strip()
    for k in ("phrases", "fixes", "quiz", "check"):
        n[k] = n.get(k) if isinstance(n.get(k), list) else []
    if not n["title"] or not n["phrases"]:
        raise RuntimeError("ノートが空（title/phrases なし）")
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--redo", nargs="*", default=[], metavar="MESSAGE_ID")
    a = ap.parse_args()
    WORK.mkdir(exist_ok=True)
    bridged = load(BRIDGE, {"bridged": {}})["bridged"]
    st = load(STATE, {"done": {}})
    since = (datetime.now(JST) - timedelta(days=a.days)).strftime("%Y-%m-%d")
    todo = [(mid, b) for mid, b in bridged.items()
            if b.get("status") == "pushed" and b.get("date", "") >= since
            and (mid not in st["done"] or mid in a.redo)]
    todo.sort(key=lambda x: x[1]["date"])
    print("レッスンのGeminiメモ %d件が未作成" % len(todo))
    rc = 0
    for mid, b in todo:
        try:
            doc_id, doc_url, hhmm = doc_of(mid)
            r = json.loads(mini("cd %s && /usr/bin/python3 karte.py resolve %s %s %s\n" % (
                APP, b["date"], hhmm or "x", json.dumps(b["student"]))).strip().splitlines()[-1])
            name = r["name"]
            print("  %s %s %s → カルテ「%s」（%s）" % (b["date"], hhmm, b["student"], name, r["how"]))
            if a.dry_run:
                continue
            text = export_text(doc_id, WORK)
            n = make_note(name, b["date"], text)
            if r["how"] == "unresolved":
                n["check"].insert(0, "カルテに同じ日時のレッスンが見つからず、生徒名「%s」で仮置き" % name)
            n.update({"student": name, "date": b["date"],
                      "source": {"memo": mid, "doc": doc_url, "made": datetime.now(JST).isoformat(timespec="seconds")}})
            blob = base64.b64encode(json.dumps(n, ensure_ascii=False).encode()).decode()
            out = mini("set -e\ncd %s\nf=$(mktemp)\necho '%s' | base64 -D > \"$f\"\n"
                       "/usr/bin/python3 notes.py add \"$f\"\nrm -f \"$f\"\n/usr/bin/python3 build_site.py\n" % (APP, blob))
            print("    " + " / ".join(out.strip().splitlines()[-2:]))
            st["done"][mid] = {"student": name, "date": b["date"], "title": n["title"],
                               "at": datetime.now(JST).isoformat(timespec="seconds")}
            save(STATE, st)
        except RateLimited as e:
            print("RATE_LIMITED（次回に回す）: %s" % str(e)[:200])
            return 2
        except Exception as e:
            print("  ⚠ 失敗 %s %s: %s" % (b.get("date"), b.get("student"), str(e)[:300]))
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
