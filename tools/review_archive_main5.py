#!/usr/bin/env python3
"""復習ページ「アーカイブが主役」5案ボードを組み立てる。
共通CSSは review-archive-5 から抜き出した review_archive_main5.base.css を使う。
  python3 tools/review_archive_main5.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "review-archive-main-5" / "index.html"
BASE, TAIL = (Path(__file__).with_name("review_archive_main5.base.css").read_text().split("/*TAIL*/"))
URL = "https://yukitchy.github.io/booking-trends-board/review-archive-main-5/"

CSS = r"""
/* 共通：見本の回 */
.u-sam{display:inline-flex;align-items:center;justify-content:center;line-height:1;font-size:calc(var(--u)*10);font-weight:800;color:#7d8db5;border:calc(var(--u)*1.5) dashed #b9cdf7;border-radius:999px;padding:calc(var(--u)*3) calc(var(--u)*7)}
.u-btn{display:flex;align-items:center;justify-content:center;gap:calc(var(--u)*6);line-height:1;background:#2563eb;color:#fff;font-weight:800;font-size:calc(var(--u)*14);border-radius:999px;padding:calc(var(--u)*12) 0;margin-top:calc(var(--u)*10)}
.u-btn.s{display:inline-flex;font-size:calc(var(--u)*12.5);padding:calc(var(--u)*9) calc(var(--u)*14);margin-top:0;white-space:nowrap}
.u-btn.o{background:#fff;color:#2563eb;box-shadow:inset 0 0 0 calc(var(--u)*2) #2563eb}
.u-hd{border-bottom:calc(var(--u)*3) solid #12275e;padding-bottom:calc(var(--u)*9)}
.u-cnt{font:800 calc(var(--u)*11.5)/1 ui-monospace,monospace;color:#2563eb}
/* おまけ（黄色まとめを小さく） */
.u-omake{display:flex;align-items:center;gap:calc(var(--u)*7);background:#fff8cc;border-radius:999px;padding:calc(var(--u)*7) calc(var(--u)*12);font-size:calc(var(--u)*11.5);font-weight:800;line-height:1.2;color:#5b4a00}
.u-omake i{font-style:normal;flex:none;width:calc(var(--u)*17);height:calc(var(--u)*17);border-radius:50%;background:#2563eb;color:#fff;display:grid;place-items:center;font-size:calc(var(--u)*10);line-height:1}
.u-omake span{flex:1}
.u-omake em{font-style:normal;color:#8a6d00}
/* 開いた回のページ（共通） */
.u-lsn .u-bk{display:flex;justify-content:space-between;align-items:center}
.u-no2{font:900 calc(var(--u)*12)/1 ui-monospace,monospace;color:#2563eb;letter-spacing:.06em;margin-top:calc(var(--u)*4)}
.u-lsn .ch{display:flex;gap:calc(var(--u)*10);margin-top:calc(var(--u)*12)}
.u-lsn .ch .n{font:900 calc(var(--u)*13)/1.6 ui-monospace,monospace;color:#2563eb;flex:none}
.u-lsn .ch .t{font-weight:900;font-size:calc(var(--u)*14.5)}
.u-lsn .ch p{font-size:calc(var(--u)*13.5);line-height:2;margin-top:calc(var(--u)*2)}
.u-toc{display:flex;gap:calc(var(--u)*5);flex-wrap:wrap;margin-top:calc(var(--u)*10)}
.u-toc span{background:#fff8cc;border-radius:999px;font-size:calc(var(--u)*11);font-weight:800;padding:calc(var(--u)*5) calc(var(--u)*9);line-height:1}
.u-pn{display:grid;grid-template-columns:1fr 1fr;gap:calc(var(--u)*8);margin-top:calc(var(--u)*14)}
.u-pn span{border:calc(var(--u)*2) solid #dbe6ff;border-radius:calc(var(--u)*12);padding:calc(var(--u)*8) calc(var(--u)*10);font-size:calc(var(--u)*11);font-weight:700;color:#5b6b93;line-height:1.35}
.u-pn span b{display:block;color:#0b2a7a;font-size:calc(var(--u)*12.5)}
.u-pn span+span{text-align:right}

/* 1 回カード＋大きなボタン */
.b1 .card{border:calc(var(--u)*2) solid #dbe6ff;border-radius:calc(var(--u)*16);padding:calc(var(--u)*13);margin-top:calc(var(--u)*10);box-shadow:0 calc(var(--u)*4) 0 #eaf0ff}
.b1 .card .r{display:flex;justify-content:space-between;align-items:center}
.b1 .card .no{font:900 calc(var(--u)*13)/1 ui-monospace,monospace;color:#2563eb;letter-spacing:.04em}
.b1 .card .h{font-weight:900;font-size:calc(var(--u)*16.5);line-height:1.35;margin:calc(var(--u)*6) 0 calc(var(--u)*8);color:#0b2a7a}
.b1 .card.sm .h{color:#7d8db5}
.b1 .card.sm .u-btn{background:#eaf0ff;color:#2563eb}

/* 2 目録リスト（第N回の大番号） */
.b2 .row{display:grid;grid-template-columns:calc(var(--u)*50) 1fr auto;gap:calc(var(--u)*10);align-items:center;border-bottom:calc(var(--u)*1.5) solid #e6edff;padding:calc(var(--u)*11) 0}
.b2 .row .n{font:900 calc(var(--u)*30)/1 ui-monospace,monospace;color:#2563eb;text-align:center}
.b2 .row .n small{display:block;font-size:calc(var(--u)*9.5);color:#7d8db5;letter-spacing:.06em;margin-top:calc(var(--u)*3)}
.b2 .row .d{font:800 calc(var(--u)*11)/1.3 ui-monospace,monospace;color:#5b6b93}
.b2 .row .h{font-weight:900;font-size:calc(var(--u)*14);line-height:1.35;color:#0b2a7a}
.b2 .row .m{font-size:calc(var(--u)*10.5);color:#7d8db5;font-weight:700;margin-top:calc(var(--u)*2)}
.b2 .row.sam .n,.b2 .row.sam .h{color:#9fb0d6}
.b2 .note{float:right;margin-top:calc(var(--u)*-2)}

/* 3 本棚（ノートの表紙を並べる） */
.b3 .shelf{display:grid;grid-template-columns:1fr 1fr;gap:calc(var(--u)*10);margin-top:calc(var(--u)*10)}
.b3 .bk{border-radius:calc(var(--u)*6) calc(var(--u)*14) calc(var(--u)*14) calc(var(--u)*6);background:#2563eb;color:#fff;padding:calc(var(--u)*12) calc(var(--u)*11) calc(var(--u)*11) calc(var(--u)*17);position:relative;min-height:calc(var(--u)*170);display:flex;flex-direction:column;box-shadow:0 calc(var(--u)*4) 0 #b9cdf7}
.b3 .bk::before{content:"";position:absolute;left:calc(var(--u)*6);top:0;bottom:0;width:calc(var(--u)*3);background:rgba(255,255,255,.35)}
.b3 .bk .no{font:900 calc(var(--u)*11)/1 ui-monospace,monospace;color:#ffe45c;letter-spacing:.06em}
.b3 .bk .d{font:900 calc(var(--u)*24)/1.1 ui-monospace,monospace;margin-top:calc(var(--u)*6)}
.b3 .bk .h{font-weight:800;font-size:calc(var(--u)*12.5);line-height:1.4;margin-top:calc(var(--u)*6);flex:1}
.b3 .bk .op{display:flex;align-items:center;justify-content:center;line-height:1;background:#ffe45c;color:#12275e;font-weight:900;font-size:calc(var(--u)*12);border-radius:999px;padding:calc(var(--u)*8) 0;margin-top:calc(var(--u)*8)}
.b3 .bk.sam{background:#dbe6ff;color:#5b6b93;box-shadow:0 calc(var(--u)*4) 0 #eaf0ff}
.b3 .bk.sam .no{color:#7d8db5}
.b3 .bk.sam .op{background:rgba(255,255,255,.7);color:#5b6b93}
.b3 .bk.gh{background:none;border:calc(var(--u)*2) dashed #b9cdf7;box-shadow:none;color:#7d8db5;align-items:center;justify-content:center;text-align:center;font-size:calc(var(--u)*11.5);font-weight:700;padding:calc(var(--u)*12)}
.b3 .bk.gh::before{display:none}

/* 4 月ごとアーカイブ */
.b4 .mo{display:flex;align-items:center;gap:calc(var(--u)*8);font-weight:900;font-size:calc(var(--u)*15);color:#0b2a7a;margin:calc(var(--u)*14) 0 calc(var(--u)*6)}
.b4 .mo::after{content:"";flex:1;height:calc(var(--u)*2);background:#e6edff}
.b4 .mo small{font:800 calc(var(--u)*11)/1 ui-monospace,monospace;color:#2563eb;order:2}
.b4 .ln{display:flex;align-items:center;gap:calc(var(--u)*10);background:#fff;border:calc(var(--u)*2) solid #dbe6ff;border-radius:calc(var(--u)*14);padding:calc(var(--u)*10) calc(var(--u)*12);margin-top:calc(var(--u)*7)}
.b4 .ln .d{flex:none;width:calc(var(--u)*44);text-align:center;font:900 calc(var(--u)*20)/1 ui-monospace,monospace;color:#2563eb}
.b4 .ln .d small{display:block;font-size:calc(var(--u)*9.5);color:#7d8db5;margin-top:calc(var(--u)*3)}
.b4 .ln .h{flex:1;font-weight:900;font-size:calc(var(--u)*13.5);line-height:1.35;color:#0b2a7a}
.b4 .ln .h small{display:block;font-weight:700;font-size:calc(var(--u)*10.5);color:#7d8db5}
.b4 .ln .ar{flex:none;width:calc(var(--u)*34);height:calc(var(--u)*34);border-radius:50%;background:#2563eb;color:#fff;display:grid;place-items:center;font-weight:900;font-size:calc(var(--u)*15);line-height:1}
.b4 .ln.sam .d,.b4 .ln.sam .h{color:#9fb0d6}.b4 .ln.sam .ar{background:#eaf0ff;color:#2563eb}
.b4 .ft{margin-top:calc(var(--u)*16)}

/* 5 最新回を大きく＋過去回ボタン */
.b5 .hero{background:#12275e;color:#fff;border-radius:calc(var(--u)*18);padding:calc(var(--u)*15);margin-top:calc(var(--u)*10)}
.b5 .hero .no{font:900 calc(var(--u)*11.5)/1 ui-monospace,monospace;color:#ffe45c;letter-spacing:.06em}
.b5 .hero .h{font-weight:900;font-size:calc(var(--u)*20);line-height:1.3;margin-top:calc(var(--u)*7)}
.b5 .hero .m{font-size:calc(var(--u)*11.5);color:#b9cdf7;margin-top:calc(var(--u)*5)}
.b5 .hero .u-btn{background:#ffe45c;color:#12275e}
.b5 .past{display:grid;grid-template-columns:1fr 1fr 1fr;gap:calc(var(--u)*7);margin-top:calc(var(--u)*4)}
.b5 .past span{border:calc(var(--u)*2) solid #dbe6ff;border-radius:calc(var(--u)*12);text-align:center;padding:calc(var(--u)*8) calc(var(--u)*2);line-height:1.25;font-size:calc(var(--u)*10);font-weight:700;color:#7d8db5}
.b5 .past span b{display:block;font:900 calc(var(--u)*16)/1.2 ui-monospace,monospace;color:#2563eb}
.b5 .past span.gh{border-style:dashed;border-color:#b9cdf7}
.b5 .tr{display:flex;justify-content:space-between;align-items:center;gap:calc(var(--u)*8)}
.b5 .tr .u-omake{padding:calc(var(--u)*5) calc(var(--u)*9);font-size:calc(var(--u)*10.5);flex:none}
"""

def phone(cls, inner, cap):
    return f'<figure><div class="phone {cls}"><div class="in">{inner}</div><div class="u-fade"></div></div><figcaption>{cap}</figcaption></figure>'

HD = '<div class="u-hd"><div class="u-ttl">トムさんの日本語ノート</div><div class="u-sm u-mut">Tom\'s Japanese notebook — lessons with Yuuki</div></div>'
OMAKE = '<div class="u-omake"><i>？</i><span>おまけ：次のレッスンで聞きたいこと <em>4つ</em></span>▾</div>'
TOC = '<div class="u-toc"><span>読み物</span><span>文法</span><span>言い直し</span><span>ことば</span><span>次までに</span></div>'
CH = ('<div class="ch"><span class="n">02</span><div><div class="t"><ruby>来年<rt>らいねん</rt></ruby>の<ruby>夏<rt>なつ</rt></ruby>、<ruby>大阪<rt>おおさか</rt></ruby>へ</div>'
      '<p><ruby>来年<rt>らいねん</rt></ruby>の<ruby>夏<rt>なつ</rt></ruby>、トムさんは<ruby>大阪<rt>おおさか</rt></ruby>で<span class="u-mk"><ruby>働<rt>はたら</rt></ruby>きながら</span>、<ruby>週末<rt>しゅうまつ</rt></ruby>は<ruby>観光<rt>かんこう</rt></ruby>します。</p></div></div>')
PLAY = '<div class="u-play"><i></i><span>ぜんぶ続けて聞く</span><b>6:28</b></div>'

def lesson(back, extra_top="", bottom=""):
    return (f'<div class="u-lsn">'
            f'<div class="u-bk"><span>{back}</span><span class="u-cnt">1 / 1</span></div>'
            f'{extra_top}<div class="u-no2">第1回 · 12/15（60分）</div>'
            '<div class="u-ttl">夏の大阪・4月の旅行・冬休み</div>'
            f'{TOC}{PLAY}{CH}{bottom}</div>')

PN = '<div class="u-pn"><span>← 前の回<b>なし（第1回）</b></span><span>次の回 →<b>第2回 12/22（見本）</b></span></div>'

PLANS = []

# ── 1
top1 = (HD + '<span class="u-k">これまでの回 · 1回分ずつたまります</span>'
        '<div class="card sm"><div class="r"><span class="no">第2回 · 見本</span><span class="u-sam">見本</span></div><div class="h">次の回はこの位置（一番上）に足される</div><div class="u-btn">この回をひらく ▶</div></div>'
        '<div class="card"><div class="r"><span class="no">第1回 · 12/15 · 60分</span><span class="u-chip y">NEW</span></div>'
        '<div class="h">夏の大阪・4月の旅行・冬休み</div><div class="u-chips"><span class="u-chip">〜ながら</span><span class="u-chip">〜たがっている</span><span class="u-chip">〜と比べて</span></div>'
        '<div class="u-btn">この回をひらく ▶</div></div>'
        '<div style="margin-top:calc(var(--u)*14)">' + OMAKE + '</div>')
PLANS.append(dict(
    n=1, key="カードとボタン", short="1カード", rec=True,
    title="回カード＋大きな「ひらく」ボタン",
    tag="1回分を1枚のカードにして、カードごとに全幅の青いボタン。黄色は一番下の1行に",
    phones=phone("b1", top1, "トップ") + phone("b1", lesson("← これまでの回", bottom=PN), "ボタンを押したあと"),
    flow=["トップを開くと、いきなり「これまでの回」のカードが並ぶ（黄色い箱は上に置かない）",
          "カードには第何回・日付・題・文法のチップ。押すところは「この回をひらく ▶」のボタンだけ",
          "回のページの一番下に「前の回／次の回」。読み終わったら隣の回へそのまま進める",
          "次に聞きたいことは、トップ最下部の黄色い1行「おまけ」を押すと開く（ふだんは閉じている）"],
    good=["押すところがはっきり1つ。ボタンだと分かる形なので、初めての生徒でも迷わない",
          "今の本番（カード一覧）からの作り変えが一番少ない。並び順と黄色の位置を動かすだけ",
          "回のページに前後の回ボタンが付き、アーカイブとして行き来できる"],
    care=["1枚が縦に大きいので、20回たまると下までのスクロールが長い（10回を超えたら月で畳む案4を足せる）"],
    m=(92, 88, 95), total=91))

# ── 2
top2 = ('<div class="u-hd"><div class="u-ttl">トムさんの日本語ノート</div><div class="u-sm u-mut">全1回 · 新しい回が上</div></div>'
        '<span class="u-k">レッスンの記録 · Lesson archive</span>'
        '<div class="row sam"><div class="n">03<small>見本</small></div><div><div class="d">1/5</div><div class="h">3回目はここに入る</div></div><span class="u-btn s o">読む</span></div>'
        '<div class="row sam"><div class="n">02<small>見本</small></div><div><div class="d">12/22</div><div class="h">2回目はここに入る</div></div><span class="u-btn s o">読む</span></div>'
        '<div class="row"><div class="n">01<small>12/15</small></div><div><div class="d">60分 · 読み物 6:28</div><div class="h">夏の大阪・4月の旅行・冬休み</div><div class="m">文法 4 · 言い直し 6 · ことば 25</div></div><span class="u-btn s">読む ▶</span></div>'
        '<div style="margin-top:calc(var(--u)*14)">' + OMAKE + '</div>')
PLANS.append(dict(
    n=2, key="目録リスト", short="2目録",
    title="第N回の目録リスト",
    tag="大きな回番号＋題＋右端の「読む」ボタンを1行ずつ。たくさん並んでも一覧で見渡せる",
    phones=phone("b2", top2, "トップ") + phone("b2", lesson("← レッスンの記録", bottom=PN), "「読む」を押したあと"),
    flow=["トップは「レッスンの記録」の目録だけ。1回分が1行で、左に大きな回番号（01・02…）",
          "行の右端に「読む ▶」ボタン。行のどこを押しても開く",
          "回のページは今の中身のまま、上に第何回・下に前後の回ボタン",
          "黄色は目録の下に1行だけ（おまけ・閉じた状態）"],
    good=["1画面に5〜6回分見えるので「アーカイブ」らしさが一番強い",
          "回番号が大きいので「何回やったか」がひと目で分かり、続ける励みになる",
          "30回たまってもトップが長くなりにくい"],
    care=["1行が小さいので、文法のチップは載せられない（回のページで見る）",
          "ボタンが小さめ。スマホで押し間違えないよう行全体を押せるようにする"],
    m=(95, 80, 90), total=88))

# ── 3
top3 = (HD + '<span class="u-k">ノートの本棚 · 1回 = 1冊</span>'
        '<div class="shelf">'
        '<div class="bk"><span class="no">第1回 · NEW</span><span class="d">12/15</span><span class="h">夏の大阪・4月の旅行・冬休み</span><span class="op">ひらく</span></div>'
        '<div class="bk sam"><span class="no">第2回 · 見本</span><span class="d">12/22</span><span class="h">2冊目はここに並ぶ</span><span class="op">ひらく</span></div>'
        '<div class="bk gh">次の回が<br>増えていきます</div>'
        '</div>'
        '<div style="margin-top:calc(var(--u)*14)">' + OMAKE + '</div>')
PLANS.append(dict(
    n=3, key="本棚", short="3本棚",
    title="ノートの本棚",
    tag="1回分を1冊のノートの表紙にして2列で並べる。表紙の黄色い「ひらく」を押して読む",
    phones=phone("b3", top3, "トップ") + phone("b3", lesson("← 本棚にもどる", bottom=PN), "「ひらく」を押したあと"),
    flow=["トップはノートの表紙が2列に並ぶ本棚。表紙には第何回・大きな日付・題",
          "表紙の下の黄色いボタン「ひらく」で、その回のページへ",
          "回が増えるたびに本棚の左上に1冊ずつ増える",
          "黄色まとめは本棚の下の1行（おまけ）"],
    good=["「1回＝1冊」で、たまっていく感じが目に見えて楽しい",
          "今のOGP（ノートの1ページ）と見た目がつながる",
          "2列なので縦の長さはカードの半分で済む"],
    care=["表紙に入る文字が少ない。題が長い回は2行で切れる",
          "表紙の青が強く、黄色ボタンと合わせて画面がにぎやかになる"],
    m=(88, 84, 80), total=84))

# ── 4
top4 = (HD + '<span class="u-k">レッスンのアーカイブ</span>'
        '<div class="mo">2027年1月<small>1回 · 見本</small></div>'
        '<div class="ln sam"><div class="d">5<small>1月</small></div><div class="h">3回目はここに入る<small>見本</small></div><div class="ar">›</div></div>'
        '<div class="mo">2026年12月<small>2回</small></div>'
        '<div class="ln sam"><div class="d">22<small>12月</small></div><div class="h">2回目はここに入る<small>見本</small></div><div class="ar">›</div></div>'
        '<div class="ln"><div class="d">15<small>12月</small></div><div class="h">夏の大阪・4月の旅行・冬休み<small>第1回 · 60分 · 読み物 6:28</small></div><div class="ar">›</div></div>'
        '<div class="ft">' + OMAKE + '</div>')
PLANS.append(dict(
    n=4, key="月ごと", short="4月ごと",
    title="月ごとアーカイブ",
    tag="「2026年12月」の見出しの下に、その月の回をボタンの行で並べる。ブログの月別アーカイブの形",
    phones=phone("b4", top4, "トップ") + phone("b4", lesson("← アーカイブ", bottom=PN), "行を押したあと"),
    flow=["トップは月の見出し（2026年12月・2回）ごとに回が並ぶ",
          "1回分は日付が大きい横長のボタン。右の青い丸「›」で押せると分かる",
          "回が多くなったら、古い月は見出しだけにして畳める",
          "黄色まとめはアーカイブの一番下に1行（おまけ）"],
    good=["日付で探しやすい。「12月の最初のレッスン」を思い出しやすい",
          "何十回たまっても月で畳めるので、長く続けるほど効いてくる",
          "行が横長のボタンなので押しやすい"],
    care=["回が1〜2回のうちは見出しばかり目立って寂しく見える",
          "題より日付が主役なので、話題で探すのは少し弱い"],
    m=(90, 86, 85), total=86))

# ── 5
top5 = ('<div class="u-hd"><div class="tr"><div class="u-ttl">トムさんの日本語ノート</div></div><div class="u-sm u-mut">Tom\'s Japanese notebook</div></div>'
        '<div class="hero"><span class="no">いちばん新しい回 · 第1回 · 12/15</span><div class="h">夏の大阪・4月の旅行・冬休み</div><div class="m">60分 · 読み物 6:28 · ことば 25</div><div class="u-btn">この回をひらく ▶</div></div>'
        '<span class="u-k">これまでの回 · Archive</span>'
        '<div class="past"><span><b>01</b>12/15</span><span class="gh"><b>02</b>見本</span><span class="gh"><b>03</b>見本</span></div>'
        '<div style="margin-top:calc(var(--u)*14)"><div class="u-omake"><i>？</i><span>おまけ：次に聞きたいこと</span>▾</div></div>')
PLANS.append(dict(
    n=5, key="最新＋過去ボタン", short="5最新＋過去",
    title="いちばん新しい回を大きく＋過去回は番号ボタン",
    tag="最新の回だけ紺の大きなカードにして「ひらく」。その下に過去の回を番号ボタンで3列に並べる",
    phones=phone("b5", top5, "トップ") + phone("b5", lesson("← トップ", bottom=PN), "ボタンを押したあと"),
    flow=["トップの一番上に、いちばん新しい回の紺のカードと黄色い「この回をひらく」ボタン",
          "その下に「これまでの回」を 01・02・03… の番号ボタンで3列に並べる",
          "番号ボタンを押すと、その回のページへ",
          "黄色まとめはさらに下に小さく1行（おまけ）"],
    good=["レッスン直後に一番読みたい「今回」がすぐ押せる",
          "過去回が番号ボタンなので30回たまっても短い"],
    care=["過去回は番号と日付だけで、題が見えない。どの回に何があったか探しにくい",
          "最新回だけ見た目が違うので、アーカイブ全体の一覧感は弱い"],
    m=(78, 90, 88), total=82))


def plan_html(p):
    rec = '<span class="rec">推し</span>' if p.get("rec") else ""
    flow = "".join(f'<div><i>{i}</i><span>{t}</span></div>' for i, t in enumerate(p["flow"], 1))
    good = "".join(f"<li>{t}</li>" for t in p["good"])
    care = "".join(f"<li>{t}</li>" for t in p["care"])
    a, b, c = p["m"]
    return f'''<section class="plan" id="p{p["n"]}">
<div class="hd"><div class="num">0{p["n"]}</div><div class="tx"><h3>{p["title"]}{rec}</h3><p class="tag">{p["tag"]}</p></div></div>
<div class="mock"><div class="pair">{p["phones"]}</div>
<div class="flow"><span class="lbl">見え方と使い方</span>{flow}</div></div>
<div class="grid"><div class="cell"><h4>いいところ</h4><ul>{good}</ul></div><div class="cell"><h4>気をつける点</h4><ul>{care}</ul></div></div>
<div class="meter">アーカイブらしさ<div class="bar"><i style="width:{a}%"></i></div>押しやすさ<div class="bar"><i style="width:{b}%"></i></div>黄色のおまけ感<div class="bar"><i style="width:{c}%"></i></div></div>
<button class="pick" data-pick="復習ページのアーカイブ化は {p["n"]} {p["title"]} で進めて">{p["n"]} これにする</button>
</section>
'''

rows = "".join(
    f'<tr><td>{p["n"]} {p["key"]}{"<span class=rec>推し</span>" if p.get("rec") else ""}</td><td>{p["tag"]}</td>'
    f'<td>{p["m"][0]}</td><td>{p["m"][1]}</td><td>{p["m"][2]}</td><td><b>{p["total"]}</b></td></tr>' for p in PLANS)
bars = "".join(
    f'<div class="sb"><span>{p["n"]} {p["key"]}</span><span class="tr"><i style="width:{p["total"]}%"></i></span><span class="v">{p["total"]}</span></div>'
    for p in sorted(PLANS, key=lambda x: -x["total"]))
side = "".join(f'<a href="#p{p["n"]}">{p["n"]} {p["key"]}</a>' for p in PLANS)
rail = "".join(
    f'<button type="button" data-plan="p{p["n"]}"{" class=on" if p["n"] == 1 else ""}><img src="img/thumb-{p["n"]}.jpg" alt=""><span>{p["short"]}</span></button>'
    for p in PLANS)

HTML = f'''<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>復習ページ アーカイブが主役の5案</title>
<meta name="description" content="復習ページのトップを、各回のアーカイブが主役でボタンを押して開く形にする5案。黄色い「次に聞きたいこと」は小さなおまけに。生徒名は仮名。">
<meta property="og:title" content="復習ページ アーカイブが主役の5案">
<meta property="og:description" content="各回をボタンで開くアーカイブ形式に。回カード・目録リスト・本棚・月ごと・最新＋過去ボタンの5案（生徒名は仮名）。">
<meta property="og:type" content="website">
<meta property="og:image" content="{URL}og-20261215.jpg">
<meta property="og:url" content="{URL}">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="noindex">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='22' fill='%232563eb'/><text x='50' y='72' font-size='56' font-weight='900' fill='%23ffe45c' text-anchor='middle'>帳</text></svg>">
<style>{BASE}{CSS}
{TAIL}</style>
</head><body>
<div class="wrap">
<aside>
<a href="#compare">まず比べる</a>
{side}
<a href="#final">推し案</a>
<div class="sp"></div>
</aside>
<main><div class="col">
<div class="kicker">復習ページ ＼ アーカイブが主役 ／</div>
<h1>復習を<span class="hl">各回アーカイブ</span>に5案</h1>
<p class="lead">今の復習ページは、開くと<b>黄色い「次のレッスンで聞きたいこと」が一番上</b>にあって、その下に回のカードが続く。これを<b>「これまでの回」が主役で、回ごとのボタンを押すと開く</b>形に組み替える5案。どの案も黄色まとめは<b>一番下の小さな1行（おまけ・ふだんは閉じている）</b>にした。左がトップ、右がボタンを押したあとの回のページ。</p>
<div class="alert"><b>生徒名は仮名（トムさん）。</b>このボードは公開URLなので本名は入れていない。中身は12/15の1回分だけで、2回目以降の行は「見本」と書いた並び方の見本（話題は入れていない）。本番の復習ページ（2人分）はまだ変えていない。生徒への送信もしていない。</div>

<h2 id="compare"><span class="bk">＼</span> まず比べる <span class="bk">／</span></h2>
<p class="sub">アーカイブらしさ＝開いた瞬間に「回が1つずつたまっている」と分かるか。押しやすさ＝どこを押せば開くかが迷わず分かるか。黄色のおまけ感＝黄色まとめが主役を邪魔しない小ささか。</p>
<div class="tblwrap cmp"><table>
<colgroup><col style="width:20%"><col style="width:44%"><col style="width:10%"><col style="width:9%"><col style="width:9%"><col style="width:8%"></colgroup>
<tr><th>案</th><th>トップの形</th><th>アーカイブ</th><th>押しやすさ</th><th>黄色おまけ</th><th>総合</th></tr>
{rows}
</table></div>
<div class="scorebars" aria-label="総合スコア">{bars}</div>

{"".join(plan_html(p) for p in PLANS)}
<div class="final" id="final" style="border:3px solid #2563eb"><h2>決定：案4「月ごとアーカイブ」をメインに、一番上に案5「いちばん新しい回の大きなカード」で本番反映済み（12/15）</h2><p>トップは 紺の最新回カード（黄色の「この回をひらく」）→ 月見出しごとの回ボタン → 一番下に「おまけ：次のレッスンで聞きたいこと」を畳んで1行。回のページは「← アーカイブ」「第N回 · N / 全体」と、下に前の回・次の回・アーカイブにもどるボタン。2人分とも URL・合言葉は変わらない。</p></div>
<div class="final">
<h2>推し案は1「回カード＋大きな『ひらく』ボタン」</h2>
<p>押すところが「この回をひらく ▶」の1つだけで、生徒が初めて開いても迷わない。今の本番は回のカードがすでにあるので、黄色い箱を一番下の小さな1行に移して、カードに全幅ボタンと「第何回」、回のページに前後の回ボタンを足すだけで済む。2人分とも合言葉・URLは変わらない。</p>
<p>回が10回を超えてスクロールが長くなってきたら、案4の月見出しで古い月を畳む形を足すのがきれい。一覧の見渡しを最優先にするなら案2（目録リスト）。</p>
<p>次の一手：案が決まったら、本番テンプレ（tools/review_archive.tpl.html）を組み替えて2人分を作り直し、スマホ幅で実画面を見てから報告する。番号を選んでコピーして、チャットに貼ってやぁん。</p>
</div>
<footer>復習ページ アーカイブが主役の5案 ／ 2026-12-15 ／ 生徒名は仮名（トムさん）。2回目以降は並び方の見本。本番の復習ページは未変更・生徒への送信なし</footer>
</div></main></div>

<nav class="rail" aria-label="案へのジャンプ">{rail}</nav>
<div id="shot"></div>
<script>
function jumpPlan(id){{
  document.querySelectorAll('.rail button').forEach(b=>b.classList.toggle('on',b.dataset.plan===id));
  document.getElementById(id).scrollIntoView({{behavior:'smooth',block:'start'}});
}}
document.querySelectorAll('.rail button').forEach(b=>b.addEventListener('click',()=>jumpPlan(b.dataset.plan)));
const planObserver=new IntersectionObserver(entries=>{{
  entries.forEach(e=>{{if(e.isIntersecting){{document.querySelectorAll('.rail button').forEach(b=>b.classList.toggle('on',b.dataset.plan===e.target.id));}}}});
}},{{rootMargin:'-40% 0px -55% 0px'}});
document.querySelectorAll('.plan').forEach(p=>planObserver.observe(p));
document.querySelectorAll('.pick').forEach(b=>b.addEventListener('click',async()=>{{
  const t=b.dataset.pick;
  try{{await navigator.clipboard.writeText(t);b.textContent='コピーした。チャットに貼ってやぁん';}}
  catch(e){{b.textContent=t;}}
  b.classList.add('done');
}}));
const sm=location.hash.match(/^#shot(\\d)$/);
if(sm){{const m=document.querySelector('#p'+sm[1]+' .pair figure .phone').cloneNode(true);document.getElementById('shot').appendChild(m);document.body.classList.add('shot');}}
</script></body></html>
'''
OUT.write_text(HTML)
print("wrote", OUT, len(HTML))
