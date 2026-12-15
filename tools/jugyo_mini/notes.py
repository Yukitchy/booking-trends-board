#!/usr/bin/env python3
"""じゅぎょうログ（mini・実名）復習ノートの正本と、生徒用リンクの発行。

mini 上で動く（/usr/bin/python3 3.9・標準ライブラリ＋openssl コマンドだけ）。
このファイル自体には誰のデータも入っていない。データは mini の ~/jugyo-log/data/ にだけ置く。

  正本          ~/jugyo-log/data/notes.json
                  {"students": {"<カルテの名前>": {"pub": {"id","key","issued"} | null,
                                                  "notes": [ノート…]}}}
  先生側データ  ~/jugyo-log/site/review-notes-data.js   （build_site.py が作るサイトの一部）
  生徒ページ    ~/booking-trends-board/lesson-notes/<id>/index.html
                  中身は AES-256-CTR＋HMAC-SHA256 で暗号化。鍵は URL の # の後ろにだけ入る
                  （# 以降はサーバーにも GitHub にも送られない）。公開リポジトリには暗号文しか載らない。
                  生徒ページに入るのは「確認OK（status=ok）」にしたノートだけ。下書きは入らない。

ノート1枚の形（gemini_note.py が Geminiメモから作る。status は最初 draft）
  {"date","title","title_en","phrases":[{"jp","kana","en"}],"grammar":{"point","en","ex":[]},
   "fixes":[{"wrong","right","why"}],"homework","quiz":[{"q","a"}],"comment",
   "status":"draft|ok","check":["先生だけが見る確認メモ"],"source":{"memo","doc"}}

使い方
  notes.py add lesson.json        # 1枚足す（同じ生徒・同じ日は差し替え。差し替えたら下書きに戻る）
  notes.py approve 名前 日付      # 確認OK → 生徒ページに載る
  notes.py unapprove 名前 日付    # 下書きに戻す（生徒ページから外れる）
  notes.py issue 名前             # 生徒用リンクを発行（発行済みならそのリンクを返す）
  notes.py rotate 名前            # リンクを作り直す（古いリンクは開けなくなる）
  notes.py publish                # 生徒ページを作り直して GitHub へ push
  notes.py list
"""
import base64, datetime as dt, hashlib, hmac, json, os, re, secrets, shutil, subprocess, sys
from pathlib import Path

HOME = Path.home()
BASE = Path(os.environ.get("JUGYO_HOME", HOME / "jugyo-log"))
DATA = BASE / "data" / "notes.json"
SITE = BASE / "site"
REPO = Path(os.environ.get("JUGYO_PUB_REPO", HOME / "booking-trends-board"))
PUB_DIR = "lesson-notes"
PUB_URL = "https://yukitchy.github.io/booking-trends-board/" + PUB_DIR + "/"
ID_RE = re.compile(r"^[A-Za-z0-9]{16}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TEACHER_ONLY = ("status", "check", "source")


# ---------- 正本 ----------
def load():
    if DATA.exists():
        return json.loads(DATA.read_text(encoding="utf-8"))
    return {"students": {}}


def save(d):
    DATA.parent.mkdir(parents=True, exist_ok=True)
    tmp = DATA.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(DATA)
    # 1日1つ履歴を残す（ノートを消す事故の保険）
    bk = DATA.parent / "backup"
    bk.mkdir(exist_ok=True)
    shutil.copy2(DATA, bk / ("notes-" + dt.date.today().isoformat() + ".json"))


def url_of(pub):
    return PUB_URL + pub["id"] + "/#k=" + pub["key"]


def stu(d, name):
    if name not in d["students"]:
        raise SystemExit("生徒がいない: " + name)
    return d["students"][name]


def validate(n):
    if not DATE_RE.match(n.get("date", "")):
        raise SystemExit("date が YYYY-MM-DD でない")
    if not n.get("title"):
        raise SystemExit("title が空")
    for k in ("phrases", "fixes", "quiz", "check"):
        if not isinstance(n.get(k, []), list):
            raise SystemExit(k + " は配列")


def add(n):
    validate(n)
    name = n.pop("student")
    n["status"] = "draft"
    d = load()
    s = d["students"].setdefault(name, {"pub": None, "notes": []})
    s["notes"] = [x for x in s["notes"] if x["date"] != n["date"]] + [n]
    s["notes"].sort(key=lambda x: x["date"], reverse=True)
    save(d)
    return name, n["date"]


def set_status(name, date, status):
    d = load()
    s = stu(d, name)
    hit = [x for x in s["notes"] if x["date"] == date]
    if not hit:
        raise SystemExit("ノートがない: %s %s" % (name, date))
    hit[0]["status"] = status
    save(d)
    return bool(s.get("pub"))


def new_id():
    return "".join(c for c in secrets.token_urlsafe(24) if c.isalnum())[:16]


def issue(name, rotate=False):
    d = load()
    s = stu(d, name)
    if s.get("pub") and not rotate:
        return url_of(s["pub"]), False
    s["pub"] = {"id": new_id(), "key": base64.urlsafe_b64encode(os.urandom(32)).decode().rstrip("="),
                "issued": dt.date.today().isoformat()}
    save(d)
    return url_of(s["pub"]), True


# ---------- 暗号化（WebCrypto で復号できる形） ----------
def encrypt(key_b64u, plaintext):
    K = base64.urlsafe_b64decode(key_b64u + "=" * (-len(key_b64u) % 4))
    ek = hmac.new(K, b"jugyo-enc", hashlib.sha256).digest()
    mk = hmac.new(K, b"jugyo-mac", hashlib.sha256).digest()
    iv = os.urandom(8) + bytes(8)  # 下位64bitを0にしてカウンタのあふれを避ける
    ct = subprocess.run(["openssl", "enc", "-aes-256-ctr", "-K", ek.hex(), "-iv", iv.hex(), "-nosalt"],
                        input=plaintext, capture_output=True, check=True).stdout
    if len(ct) != len(plaintext):
        raise RuntimeError("openssl の出力長が合わない")
    tag = hmac.new(mk, iv + ct, hashlib.sha256).digest()
    return base64.b64encode(iv + ct + tag).decode()


def first_name(name):
    return re.split(r"\s+", name.strip())[0] or name


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="referrer" content="no-referrer">
<title>Japanese review notes</title>
<meta property="og:title" content="Japanese review notes">
<meta property="og:description" content="Your notes from each lesson.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%232563eb'/%3E%3Crect x='14' y='12' width='36' height='42' rx='5' fill='%23fff'/%3E%3Cpath d='M21 24h22M21 32h22M21 40h14' stroke='%23ffe45c' stroke-width='5' stroke-linecap='round'/%3E%3C/svg%3E">
<script>__VIEW__</script>
</head><body class="rn-student">
<main class="rn-page">
<header class="rn-head">
<div class="rn-brand"><span class="rn-mark" aria-hidden="true"></span>Japanese review notes</div>
<h1 id="rn-name">&nbsp;</h1>
<p class="rn-lead">One note after every lesson. Newest first — tap an older lesson to open it.<br><span lang="ja">毎回のレッスンのあとに1枚ずつ増えます。</span></p>
</header>
<div id="rn-notes"><div class="rn-empty">Opening your notes…</div></div>
<footer class="rn-foot">This page is only for you. Please don't share the link.<br><span lang="ja">このページはあなた専用です。リンクは他の人に送らないでください。</span></footer>
</main>
<script>
(async()=>{
const B="__BLOB__",box=document.getElementById("rn-notes");
const fail=m=>{box.innerHTML='<div class="rn-empty">'+m+'</div>'};
try{
  const k=new URLSearchParams(location.hash.slice(1)).get("k");
  if(!k)return fail("Please open the full link your teacher sent you (it ends with #k=…).<br><span lang=ja>先生から届いたリンクを、最後まで全部コピーして開いてください。</span>");
  const u=s=>Uint8Array.from(atob(s.replace(/-/g,"+").replace(/_/g,"/")+"===".slice((s.length+3)%4)),c=>c.charCodeAt(0));
  const raw=Uint8Array.from(atob(B),c=>c.charCodeAt(0)),S=crypto.subtle,E=new TextEncoder();
  const hk=await S.importKey("raw",u(k),{name:"HMAC",hash:"SHA-256"},false,["sign"]);
  const ek=await S.sign("HMAC",hk,E.encode("jugyo-enc")),mk=await S.sign("HMAC",hk,E.encode("jugyo-mac"));
  const n=raw.length,iv=raw.slice(0,16),ct=raw.slice(16,n-32),tag=raw.slice(n-32);
  const mkey=await S.importKey("raw",mk,{name:"HMAC",hash:"SHA-256"},false,["verify"]);
  if(!await S.verify("HMAC",mkey,tag,raw.slice(0,n-32)))return fail("This link is not complete or has been replaced. Please ask your teacher for the newest link.<br><span lang=ja>リンクが途中で切れているか、新しいリンクに変わっています。先生に最新のリンクを聞いてください。</span>");
  const akey=await S.importKey("raw",ek,{name:"AES-CTR"},false,["decrypt"]);
  const d=JSON.parse(new TextDecoder().decode(await S.decrypt({name:"AES-CTR",counter:iv,length:64},akey,ct)));
  document.getElementById("rn-name").textContent=d.name;
  document.title=d.name+" — Japanese review notes";
  RN.mount(box,d.notes);
}catch(e){fail("Could not open the notes on this browser. Please try another browser.<br><span lang=ja>このブラウザでは開けませんでした。別のブラウザで試してください。</span>")}
})();
</script>
</body></html>
"""

INDEX = ('<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">'
         '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Review notes</title></head>'
         '<body style="font-family:sans-serif;padding:40px 20px;color:#14265e;background:#fffdf4">'
         '<p>Please open the link your teacher sent you.<br>先生から届いたリンクを開いてください。</p></body></html>\n')


def student_payload(name, s):
    notes = [{k: v for k, v in n.items() if k not in TEACHER_ONLY}
             for n in sorted(s["notes"], key=lambda x: x["date"], reverse=True) if n.get("status") == "ok"]
    return {"name": first_name(name), "notes": notes}


def write_pages():
    """REPO/lesson-notes/ を正本どおりに作り直す。変わったファイル数を返す。"""
    d = load()
    view = (SITE / "review-note-view.js").read_text(encoding="utf-8").replace("</script", "<\\/script")
    out = REPO / PUB_DIR
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(INDEX, encoding="utf-8")
    keep = {}
    for name, s in d["students"].items():
        if s.get("pub"):
            keep[s["pub"]["id"]] = (name, s)
    for p in out.iterdir():  # 作り直し・取り消し済みのリンクは消す（自分の形式のディレクトリだけ）
        if p.is_dir() and ID_RE.match(p.name) and p.name not in keep:
            shutil.rmtree(p)
    for pid, (name, s) in keep.items():
        blob = encrypt(s["pub"]["key"], json.dumps(student_payload(name, s), ensure_ascii=False).encode("utf-8"))
        page = out / pid
        page.mkdir(exist_ok=True)
        f = page / "index.html"
        new = PAGE.replace("__VIEW__", view).replace("__BLOB__", blob)
        # 中身（承認済みノート）が変わっていなければ書き換えない＝無駄なコミットを作らない
        marker = "<!--h:" + hashlib.sha256(
            (json.dumps(student_payload(name, s), ensure_ascii=False, sort_keys=True) + s["pub"]["key"] + view).encode()
        ).hexdigest()[:16] + "-->"
        if f.exists() and marker in f.read_text(encoding="utf-8"):
            continue
        f.write_text(new + marker + "\n", encoding="utf-8")


def git(*a, check=True):
    return subprocess.run(["git", "-C", str(REPO)] + list(a), capture_output=True, text=True, check=check)


def publish():
    git("pull", "--rebase", "--autostash", "-q")
    write_pages()
    git("add", "-A", PUB_DIR)
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        return "変更なし"
    git("commit", "-q", "-m", "lesson-notes: 生徒用復習ノートページを更新（暗号化済み・鍵はリンクの#以降のみ）")
    for i in range(3):
        r = git("push", "-q", "origin", "HEAD:main", check=False)
        if r.returncode == 0:
            return "push済み " + git("rev-parse", "--short", "HEAD").stdout.strip()
        git("pull", "--rebase", "-q", check=False)
    raise RuntimeError("push 失敗: " + r.stderr[-300:])


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    cmd, rest = argv[0], argv[1:]
    if cmd == "add":
        name, date = add(json.loads(Path(rest[0]).read_text(encoding="utf-8")))
        print("added (draft):", name, date)
    elif cmd in ("approve", "unapprove"):
        issued = set_status(rest[0], rest[1], "ok" if cmd == "approve" else "draft")
        print(cmd, rest[0], rest[1], "→", publish() if issued else "リンク未発行（生徒ページなし）")
    elif cmd in ("issue", "rotate"):
        url, changed = issue(rest[0], rotate=(cmd == "rotate"))
        if changed:
            print(publish())
        print(url)
    elif cmd == "publish":
        print(publish())
    elif cmd == "list":
        for name, s in load()["students"].items():
            print(name, "link:" + ("あり" if s.get("pub") else "なし"),
                  " ".join(n["date"] + ("✓" if n.get("status") == "ok" else "…") for n in s["notes"]))
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
