#!/usr/bin/env python3
"""俺の玉: 決定ログ（正本）の道具。

正本: tama-cockpit/decisions.jsonl（追記のみ・1行1決定・.gitattributes で merge=union）
  - スマホ/PCの「対応開始」で出た決定は、mini の受付サーバーが自動で追記・push する。
  - チャットで受けた決定は `record` で追記する（カードを書き換える前に必ず）。
  - ページは起動時にこのログ（＋miniの /decisions ＋端末の送信記録）を読み込み、
    各玉の最新の回答をカードに必ず重ねて表示する。ITEMS をどう書き換えても回答は消えない。
  - 同じ玉に複数の決定があれば at（UTC）が新しいものが勝つ。kind=reopen は「未決に戻す」。

カード本文（ITEMS の decision/what/hist）を回答に合わせて書き直したら `ack <id>` で
「この時刻までの回答は本文に反映した」と印を付ける。`check` は印より新しい回答＝未反映を列挙する。

使い方:
  python3 tools/tama_decisions.py check            # 未反映の回答・カード欠落を列挙（あれば exit 1）
  python3 tools/tama_decisions.py latest [id...]   # 各玉の最新の決定
  python3 tools/tama_decisions.py record 31 "回答" [--title 題] [--by chat]
  python3 tools/tama_decisions.py reopen 31 "理由"  # 未決に戻す（玉を作り直して再質問する時）
  python3 tools/tama_decisions.py ack 31 [32 ...]  # 本文に反映済みの印（ITEMS に ack:"…" を書く）
  python3 tools/tama_decisions.py sync-mini        # mini の inbox から取りこぼしを追記（受付サーバー停止時の予備）
"""
import json, os, re, subprocess, sys, uuid
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "tama-cockpit", "decisions.jsonl")
HTML = os.path.join(ROOT, "tama-cockpit", "index.html")
MINI = os.path.expanduser("~/workspace/launcher-bridge/mini.sh")
LINE_RE = re.compile(r"^玉(\d+)「(.*?)」→ (.*)$", re.S)


def now_z():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_log():
    out, seen = [], set()
    if not os.path.exists(LOG):
        return out
    with open(LOG, encoding="utf-8") as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            try:
                d = json.loads(raw)
            except Exception:
                continue
            k = "%s#%s" % (d.get("src"), d.get("tama"))
            if k in seen:  # union merge で重複した行は1つに数える
                continue
            seen.add(k)
            out.append(d)
    return out


def append(recs):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        for d in recs:
            f.write(json.dumps(d, ensure_ascii=False, sort_keys=True) + "\n")


def latest_by_id(log):
    best = {}
    for d in log:
        t = int(d["tama"])
        if t not in best or d.get("at", "") >= best[t].get("at", ""):
            best[t] = d
    return best


def items_meta(html=None):
    """ITEMS 配列から id → {lane, ack, reopen, has_decision} を拾う（JSリテラルなので正規表現で）"""
    html = html if html is not None else open(HTML, encoding="utf-8").read()
    body = html.split("const ITEMS=[", 1)[1].split("\n];", 1)[0]
    meta = {}
    for chunk in re.split(r"\n(?=\{id:\d+,)", "\n" + body):
        m = re.match(r"\{id:(\d+),", chunk)
        if not m:
            continue
        head = chunk.split("\nwhat:", 1)[0]
        g = lambda f: (re.search(r'\b%s:"([^"]*)"' % f, head) or [None, None])[1]
        meta[int(m.group(1))] = {"lane": g("lane"), "ack": g("ack") or "", "reopen": g("reopen") or "",
                                 "has_decision": bool(re.search(r"\bdecision:\"", head)), "title": g("title")}
    return meta


def effective(log, meta):
    """各玉の『効いている』最新決定（reopen 印より後、kind=reopen なら None）"""
    res = {}
    for t, d in latest_by_id(log).items():
        m = meta.get(t, {})
        if m.get("reopen") and d.get("at", "") <= m["reopen"]:
            continue
        res[t] = d
    return res


def cmd_check(args):
    log, meta = read_log(), items_meta()
    bad = 0
    for t, d in sorted(latest_by_id(log).items()):
        m = meta.get(t)
        if m is None:
            print("カード欠落  玉%s: 回答「%s」(%s) があるのに ITEMS にカードが無い" % (t, d["answer"][:40], d["at"]))
            bad += 1
            continue
        if m["lane"] == "done":  # 済みの玉は閉じた案件として扱う（ページ側と同じ判定）
            continue
        if d.get("at", "") > (m["ack"] or "") and d.get("at", "") > (m["reopen"] or ""):
            print("未反映      玉%s「%s」: %s の回答「%s」がカード本文に未反映（ack=%s）"
                  % (t, (m["title"] or "")[:24], d["at"], d["answer"][:60], m["ack"] or "なし"))
            bad += 1
    if not bad:
        print("OK: 決定ログ %d件、未反映なし" % len(log))
    return 1 if bad else 0


def cmd_latest(args):
    ids = set(int(a) for a in args)
    for t, d in sorted(latest_by_id(read_log()).items()):
        if not ids or t in ids:
            print("玉%s  %s  %-6s %s  （%s）" % (t, d["at"], d.get("kind"), d["answer"], d.get("src")))
    return 0


def _opt(args, name, default=None):
    if name in args:
        i = args.index(name)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return default


def cmd_record(args, kind="answer"):
    title = _opt(args, "--title", "")
    by = _opt(args, "--by", "chat")
    if len(args) < 2:
        print(__doc__); return 2
    t, answer = int(args[0]), " ".join(args[1:]).strip()
    if kind == "reopen" and not answer.startswith("取り消し"):
        answer = "取り消し（未決に戻す）：" + answer
    if not title:
        title = (items_meta().get(t) or {}).get("title") or ""
    d = {"tama": t, "title": title, "answer": answer, "kind": kind, "at": now_z(),
         "src": "%s:%s" % (by, uuid.uuid4().hex[:12]), "by": by}
    append([d])
    print("追記: " + json.dumps(d, ensure_ascii=False))
    if kind == "reopen":
        _set_field(t, "reopen", d["at"])
    return 0


def _set_field(t, field, value):
    html = open(HTML, encoding="utf-8").read()
    pat = re.compile(r"(\n\{id:%d,)([^\n]*)" % t)
    m = pat.search(html)
    if not m:
        raise SystemExit("玉%s のカードが ITEMS に無い" % t)
    rest = re.sub(r'%s:"[^"]*",' % field, "", m.group(2))
    html = html[:m.start()] + m.group(1) + '%s:"%s",' % (field, value) + rest + html[m.end():]
    open(HTML, "w", encoding="utf-8").write(html)


def cmd_ack(args):
    best = latest_by_id(read_log())
    for a in args:
        t = int(a)
        if t not in best:
            print("玉%s: 決定ログに回答なし（ack不要）" % t); continue
        _set_field(t, "ack", best[t]["at"])
        print("ack 玉%s = %s（%s）" % (t, best[t]["at"], best[t]["answer"][:50]))
    return 0


def cmd_sync_mini(args):
    raw = subprocess.run([MINI], input="cat ~/tama-inbox/inbox.jsonl\n", capture_output=True,
                         text=True, timeout=120).stdout
    have = set("%s#%s" % (d.get("src"), d.get("tama")) for d in read_log())
    new = []
    for line in raw.splitlines():
        if not line.startswith("{"):
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        ua = rec.get("ua", "")
        by = "iphone" if "iPhone" in ua else "ipad" if "iPad" in ua else "mac" if "Macintosh" in ua else "page"
        at = datetime.fromisoformat(rec["ts"]).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        for ln in rec.get("lines", []):
            m = LINE_RE.match(str(ln).strip())
            if not m:
                continue
            ans = m.group(3).strip()
            d = {"tama": int(m.group(1)), "title": m.group(2), "answer": ans,
                 "kind": "reopen" if ans.startswith("取り消し") else "answer",
                 "at": at, "src": "inbox:" + rec["id"], "by": by}
            if "%s#%s" % (d["src"], d["tama"]) not in have:
                new.append(d)
    append(new)
    print("mini inbox から %d件追記" % len(new))
    return 0


def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    c, args = sys.argv[1], sys.argv[2:]
    return {"check": cmd_check, "latest": cmd_latest, "record": cmd_record,
            "reopen": lambda a: cmd_record(a, "reopen"), "ack": cmd_ack,
            "sync-mini": cmd_sync_mini}.get(c, lambda a: (print(__doc__), 2)[1])(args)


if __name__ == "__main__":
    sys.exit(main())
