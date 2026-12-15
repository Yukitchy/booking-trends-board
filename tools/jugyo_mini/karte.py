#!/usr/bin/env python3
"""mini の生徒カルテ（~/student-karte/index.html・実名スナップショット）からレッスン予定を読む。

  karte.py resolve 2026-12-15 07:59 Robert   # Geminiメモの日時と名前 → カルテの生徒名
"""
import json, os, re, sys
from pathlib import Path

KARTE = Path(os.environ.get("JUGYO_KARTE", Path.home() / "student-karte" / "index.html"))


def _arr(s, key):
    i = s.find(key)
    if i < 0:
        raise SystemExit("カルテに %s が無い" % key)
    j = s.find("];", i)
    return json.loads(s[i + len(key):j + 1])


def load():
    """→ (names, kinds, events)  events = [{date, start, dur, name, src, kind}]"""
    s = KARTE.read_text(encoding="utf-8")
    names = _arr(s, "const NAMES=")
    raw = _arr(s, "const RAW=")
    kinds = _arr(s, "const KINDS=")
    ev = []
    for d, start, ni, src, kind, dur in raw:
        ds = str(d)
        ev.append({"date": ds[:4] + "-" + ds[4:6] + "-" + ds[6:], "start": start, "dur": dur,
                   "name": names[ni], "src": "italki" if src == 0 else "自社", "kind": kind})
    return names, kinds, ev


def snapshot_date():
    m = re.search(r'const TODAY="(\d{4}-\d{2}-\d{2})"', KARTE.read_text(encoding="utf-8"))
    return "%d/%d" % (int(m.group(1)[5:7]), int(m.group(1)[8:])) if m else "?"


def norm(x):
    return re.sub(r"[^a-z0-9ぁ-んァ-ヶ一-龠]", "", (x or "").lower())


def resolve(date, hhmm, name, known=()):
    """メモの日時に重なるレッスン（±40分）の生徒名を優先。無ければ名前の一致で探す。
    → (カルテの名前, 根拠)。見つからなければ (name, "unresolved")"""
    names, _, ev = load()
    try:
        h, m = map(int, hhmm.split(":"))
        t = h * 60 + m
        hits = [e for e in ev if e["date"] == date and abs(e["start"] - t) <= 40]
        if hits:
            hits.sort(key=lambda e: abs(e["start"] - t))
            # 同じ時間帯に複数いれば名前が近い方
            for e in hits:
                if norm(e["name"]).startswith(norm(name)[:4]) and norm(name):
                    return e["name"], "schedule+name"
            return hits[0]["name"], "schedule"
    except ValueError:
        pass
    pool = list(known) + names
    if name in pool:
        return name, "exact"
    pre = sorted({n for n in pool if norm(n).startswith(norm(name)) and norm(name)})
    if len(pre) == 1:
        return pre[0], "prefix"
    return name, "unresolved"


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "resolve":
        print(json.dumps(dict(zip(("name", "how"), resolve(*sys.argv[2:5]))), ensure_ascii=False))
    else:
        print(__doc__)
