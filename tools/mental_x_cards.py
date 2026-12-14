#!/usr/bin/env python3
"""メンタルよわよわ 12/12ネタボードの「ヨシくんのX投稿」カルーセルを、X本体のデータから1件ずつカード化する。

取得経路: X公式の埋め込み用シンジケーションAPI（cdn.syndication.twimg.com/tweet-result、ログイン不要・1投稿ずつ）。
タイムライン埋め込み（syndication.twitter.com/srv/timeline-profile）は 429 で塞がっているため、投稿IDを並べて1件ずつ取る。
シンジケーションは長文・引用元の本文を「…」で切ることがあるので、本文だけ api.fxtwitter.com の raw_text で全文に補う（取れなければ切れたまま）。
アイコン・画像はページ配下 x/ に保存して自前ホストする（iPhoneのキャッシュ・ホットリンク切れ対策）。

使い方: python3 tools/mental_x_cards.py            # 取得してページの X カルーセルを差し替え
       python3 tools/mental_x_cards.py --add ID    # 投稿IDを追加して再生成（新しい順に並ぶ）
"""
import datetime, html, json, math, os, re, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE_DIR = os.path.join(ROOT, "mental-yowayowa-neta-20261212")
PAGE = os.path.join(PAGE_DIR, "index.html")
ASSET_DIR = os.path.join(PAGE_DIR, "x")
IDS_FILE = os.path.join(ASSET_DIR, "ids.txt")
DATA_FILE = os.path.join(ASSET_DIR, "tweets.json")
START, END = "<!--XCARDS-->", "<!--/XCARDS-->"
JST = datetime.timezone(datetime.timedelta(hours=9))
UA = {"User-Agent": "Mozilla/5.0"}


def get(url, ua=UA):
    req = urllib.request.Request(url, headers=ua)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def token(tid):
    # react-tweet と同じ算出: ((id/1e15)*PI).toString(36) から 0 と . を除く
    x = (int(tid) / 1e15) * math.pi
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    ip, fp, s = int(x), x - int(x), ""
    while ip:
        s, ip = digits[ip % 36] + s, ip // 36
    s = (s or "0") + "."
    for _ in range(12):
        fp *= 36
        s += digits[int(fp)]
        fp -= int(fp)
    return re.sub(r"(0+|\.)", "", s)


def fetch(tid):
    d = json.loads(get(f"https://cdn.syndication.twimg.com/tweet-result?id={tid}&lang=ja&token={token(tid)}"))
    if d.get("__typename") != "Tweet":
        raise RuntimeError(d.get("__typename"))
    return d


def _full(tw, raw):
    """fxtwitter の raw_text（t.co付き全文）で本文と URL エンティティを差し替える。"""
    if not raw or len(raw.get("text", "")) <= len(tw["text"]):
        return
    tw["text"] = raw["text"]
    tw["display_text_range"] = raw.get("display_text_range") or [0, len(raw["text"])]
    urls = [{"url": f["original"], "expanded_url": f["replacement"], "display_url": f["display"]}
            for f in raw.get("facets", []) if f.get("type") == "url"]
    tw.setdefault("entities", {})["urls"] = urls


def enrich(tw):
    try:
        time.sleep(0.5)
        fx = json.loads(get(f"https://api.fxtwitter.com/{tw['user']['screen_name']}/status/{tw['id_str']}",
                            {"User-Agent": "mental-x-cards/1.0"}))["tweet"]
    except Exception as e:
        print("fx skip", tw["id_str"], e, file=sys.stderr)
        return tw
    _full(tw, fx.get("raw_text"))
    if tw.get("quoted_tweet") and fx.get("quote"):
        _full(tw["quoted_tweet"], fx["quote"].get("raw_text"))
    return tw


def save_asset(url, name):
    path = os.path.join(ASSET_DIR, name)
    if not os.path.exists(path):
        with open(path, "wb") as f:
            f.write(get(url))
    return "x/" + name


def avatar(user):
    url = user["profile_image_url_https"].replace("_normal.", "_200x200.")
    ext = os.path.splitext(url.split("?")[0])[1] or ".jpg"
    return save_asset(url, f"av-{user['screen_name']}{ext}")


def photo(m):
    base = m["media_url_https"]
    stem, ext = os.path.splitext(base.rsplit("/", 1)[1])
    return save_asset(f"{base}?format={ext.lstrip('.') or 'jpg'}&name=small", f"m-{stem}.jpg")


def jst(s):
    t = datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=datetime.timezone.utc).astimezone(JST)
    return f"{t.month}/{t.day} {t:%H:%M}"


def card_url(tw):
    return ((tw.get("card") or {}).get("binding_values", {}).get("card_url") or {}).get("string_value")


def rich_text(tw, linkify=True):
    """本文を表示範囲で切り、t.co を展開リンクに、画像URLは除去、@と#をリンク化。
    引用ボックスはそれ自体がリンクなので linkify=False で文字だけにする（a の入れ子防止）。"""
    a, b = tw.get("display_text_range", [0, len(tw["text"])])
    text = tw["text"][a:b]
    ents = tw.get("entities", {})
    links = {u["url"]: (u["expanded_url"], u["display_url"]) for u in ents.get("urls", [])}
    for m in ents.get("media", []):
        text = text.replace(m["url"], "")
    out, pos = [], 0
    for mt in re.finditer(r"https://t\.co/\w+|@\w{1,15}|[#＃][\w・ー]+", text):
        out.append(html.escape(text[pos:mt.start()]))
        tok = mt.group()
        if not linkify:
            if tok.startswith("https://t.co/"):
                tok = links.get(tok, ("", "" if tok == card_url(tw) else tok))[1]
            out.append(html.escape(tok))
        elif tok.startswith("https://t.co/"):
            if tok in links:
                exp, disp = links[tok]
                out.append(f'<a href="{html.escape(exp)}" target="_blank" rel="noopener noreferrer">{html.escape(disp)}</a>')
            elif tok != card_url(tw):  # カードURLは下のリンクカードとして出す
                out.append(html.escape(tok))
        elif tok.startswith("@"):
            out.append(f'<a href="https://x.com/{tok[1:]}" target="_blank" rel="noopener noreferrer">{html.escape(tok)}</a>')
        else:
            out.append(f'<a href="https://x.com/hashtag/{html.escape(tok[1:])}" target="_blank" rel="noopener noreferrer">{html.escape(tok)}</a>')
        pos = mt.end()
    out.append(html.escape(text[pos:]))
    return "".join(out).strip()


CHECK = ('<svg class="ck" viewBox="0 0 22 22" aria-label="認証済み"><path fill="#1D9BF0" d="M20.4 11c0-1.4-.8-2.6-2-3.2.4-1.3.1-2.8-.9-3.8s-2.4-1.3-3.8-.9C13.1 1.9 11.9 1 10.5 1S7.9 1.9 7.3 3.1c-1.3-.4-2.8-.1-3.8.9s-1.3 2.4-.9 3.8C1.4 8.4.6 9.6.6 11s.8 2.6 2 3.2c-.4 1.3-.1 2.8.9 3.8s2.4 1.3 3.8.9c.6 1.2 1.8 2 3.2 2s2.6-.8 3.2-2c1.3.4 2.8.1 3.8-.9s1.3-2.4.9-3.8c1.2-.6 2-1.8 2-3.2z"/>'
         '<path fill="#fff" d="M9.6 15.2 6 11.6l1.4-1.4 2.2 2.2 5-5L16 8.8z"/></svg>')


def who(user, cls="who"):
    ck = CHECK if user.get("is_blue_verified") or user.get("verified") else ""
    return (f'<img class="av" src="{avatar(user)}" alt="" width="44" height="44" loading="lazy">'
            f'<span class="{cls}"><b><span class="nm">{html.escape(user["name"])}</span>{ck}</b>'
            f'<span>@{html.escape(user["screen_name"])}</span></span>')


def photos(tw, n=4):
    ms = [m for m in tw.get("mediaDetails", []) if m.get("type") == "photo"]
    if not ms:
        return ""
    shown, cells = ms[:n], []
    for i, m in enumerate(shown):
        more = len(ms) - n if i == len(shown) - 1 and len(ms) > n else 0
        tag = f'<span class="more">+{more}</span>' if more else ""
        cells.append(f'<span class="pc"><img src="{photo(m)}" alt="" loading="lazy">{tag}</span>')
    return f'<span class="pg n{len(shown)}">{"".join(cells)}</span>'


def link_card(tw):
    if not tw.get("card"):
        return ""
    bv = tw["card"]["binding_values"]
    sv = lambda k: (bv.get(k) or {}).get("string_value", "")
    img = (bv.get("summary_photo_image_large") or bv.get("thumbnail_image_large") or {}).get("image_value", {}).get("url")
    url = sv("card_url")
    for u in tw.get("entities", {}).get("urls", []):
        if u["url"] == url:
            url = u["expanded_url"]
    im = f'<img src="{save_asset(img, "c-" + tw["id_str"] + ".jpg")}" alt="" loading="lazy">' if img else ""
    return (f'<a class="lc" href="{html.escape(url)}" target="_blank" rel="noopener noreferrer">{im}'
            f'<span class="lt"><small>{html.escape(sv("vanity_url") or sv("domain"))}</small>'
            f'<b>{html.escape(sv("title"))}</b></span></a>')


def card(tw):
    u = tw["user"]
    url = f'https://x.com/{u["screen_name"]}/status/{tw["id_str"]}'
    quote = ""
    q = tw.get("quoted_tweet")
    if q:
        qu = q["user"]
        qurl = f'https://x.com/{qu["screen_name"]}/status/{q["id_str"]}'
        quote = (f'<a class="qt" href="{qurl}" target="_blank" rel="noopener noreferrer">'
                 f'<span class="qh">{who(qu, "qwho")}</span>'
                 f'<span class="qb">{rich_text(q, False)}</span>{photos(q)}</a>')
    rep = tw.get("in_reply_to_screen_name")
    rep = f'<p class="rp">返信先：@{html.escape(rep)}</p>' if rep else ""
    return (f'<article class="post xp"><div class="ph2 xh"><span class="xu">{who(u)}</span><span class="badge x">X</span></div>'
            f'<div class="xbody">{rep}<p class="xt">{rich_text(tw)}</p>{photos(tw)}{link_card(tw)}{quote}</div>'
            f'<div class="xf"><time>{jst(tw["created_at"])}</time><span>♡ {tw.get("favorite_count", 0)}</span>'
            f'<span>返信 {tw.get("conversation_count", 0)}</span>'
            f'<a href="{url}" target="_blank" rel="noopener noreferrer">Xで開く →</a></div></article>')


def main():
    os.makedirs(ASSET_DIR, exist_ok=True)
    ids = [l.strip() for l in open(IDS_FILE) if l.strip()] if os.path.exists(IDS_FILE) else []
    if "--add" in sys.argv:
        new = sys.argv[sys.argv.index("--add") + 1]
        ids = [new] + [i for i in ids if i != new]
    tweets = []
    for tid in ids:
        try:
            tweets.append(enrich(fetch(tid)))
        except Exception as e:  # 削除・非公開になった投稿は飛ばす
            print("skip", tid, e, file=sys.stderr)
    tweets.sort(key=lambda t: int(t["id_str"]), reverse=True)
    with open(IDS_FILE, "w") as f:
        f.write("\n".join(t["id_str"] for t in tweets) + "\n")
    with open(DATA_FILE, "w") as f:
        json.dump(tweets, f, ensure_ascii=False, indent=1)
    page = open(PAGE, encoding="utf-8").read()
    a, b = page.index(START) + len(START), page.index(END)
    page = page[:a] + "".join(card(t) for t in tweets) + page[b:]
    n = len(tweets)
    page = re.sub(r'(<h2>ヨシくんのX投稿</h2><span class="cnt">)\d+', rf"\g<1>{n}", page)
    page = re.sub(r'(（全)\d+(件）)', rf"\g<1>{n}\g<2>", page)
    page = re.sub(r'(<span class="num">1 / )\d+(</span><span class="hint">[^<]*</span></div></section>\s*<div class="two">)', rf"\g<1>{n}\g<2>", page)
    open(PAGE, "w", encoding="utf-8").write(page)
    print(f"{n} cards written; fetched {datetime.datetime.now(JST):%Y-%m-%d %H:%M} JST")


if __name__ == "__main__":
    main()
