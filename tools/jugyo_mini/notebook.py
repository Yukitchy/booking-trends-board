#!/usr/bin/env python3
"""復習ノート本体（合言葉つき暗号化ページ notes/<token>/）を先生側で開く。

じゅぎょうログは http://100.89.16.80:8898/（Tailscale限定）で配信されるため、
ブラウザ側は安全な文脈でなく crypto.subtle が使えず、生徒ページを埋め込んでも
復号できない。そこで mini のサーバー側でマスター合言葉を使って復号し、
中身だけをじゅぎょうログへ返す（マスター合言葉は保存しない。内容鍵だけ
メモリにキャッシュする）。生徒側の合言葉必須はそのまま。

対応表は ~/jugyo-log/data/review-archive.json（build_site.py と共通・mini限定）。
暗号文は mini の ~/booking-trends-board/notes/<token>/ を優先し、無ければ
GitHub Pages から取る。
"""
import base64, hashlib, json, re, subprocess, sys, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import notes as N  # noqa: E402

NODE = "/opt/homebrew/bin/node"
HELPER = Path(__file__).resolve().parent / "decrypt.mjs"
PAGES = "https://yukitchy.github.io/booking-trends-board/notes/"
_key_cache = {}


def archive_map():
    p = N.BASE / "data" / "review-archive.json"
    if not p.exists():
        return {}
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return {n: v for n, v in d.items() if isinstance(v, dict) and v.get("token")}


def _fetch(token, rel):
    local = N.REPO / "notes" / token / rel
    if local.exists():
        return local.read_bytes()
    with urllib.request.urlopen(PAGES + token + "/" + rel, timeout=20) as r:
        return r.read()


def _decrypt(key, raw):
    inp = base64.b64encode(key) + b"\n" + raw
    r = subprocess.run([NODE, str(HELPER)], input=inp, capture_output=True, timeout=30)
    if r.returncode != 0:
        raise ValueError("decrypt failed")
    return r.stdout


def content_key(name, master):
    a = archive_map().get(name)
    if not a:
        raise SystemExit("復習ノート本体が無い生徒: " + name)
    token = a["token"]
    cache_id = (token, hashlib.sha256(master.encode()).hexdigest())
    if cache_id in _key_cache:
        return token, _key_cache[cache_id]
    html = _fetch(token, "index.html").decode("utf-8", "replace")
    msalt = re.search(r'MSALT="([^"]+)"', html).group(1)
    miter = int(re.search(r"MITER=(\d+)", html).group(1))
    mk = hashlib.pbkdf2_hmac("sha256", master.encode(), base64.b64decode(msalt), miter, 32)
    try:
        key = _decrypt(mk, _fetch(token, "d/master.bin"))
    except Exception:
        raise SystemExit("マスター合言葉がちがう")
    _key_cache[cache_id] = key
    return token, key


def index(name, master):
    token, key = content_key(name, master)
    data = json.loads(_decrypt(key, _fetch(token, "d/index.bin")))
    return {"title": data["title"], "title_en": data["title_en"], "start": data["start"],
            "next": data["next"], "css": data["css"], "entries": data["entries"]}


def lesson(name, master, lesson_id):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", lesson_id or ""):
        raise SystemExit("bad lesson id")
    token, key = content_key(name, master)
    return json.loads(_decrypt(key, _fetch(token, "d/%s.bin" % lesson_id)))


def audio(name, master, lesson_id, n):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", lesson_id or "") or not str(n).isdigit():
        raise SystemExit("bad audio id")
    token, key = content_key(name, master)
    return _decrypt(key, _fetch(token, "d/%s-a%s.bin" % (lesson_id, n)))
