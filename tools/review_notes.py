#!/usr/bin/env python3
"""じゅぎょうログ 日本語復習ノート — 毎回のレッスンごとに1枚ずつ足していく仕組み。

  データの正本 : tools/review_notes_src.json   （生徒ごとの token とノート一覧）
  先生側       : lesson-cockpit/review-notes-data.js  （復習ノートタブが読む。全生徒）
  生徒側       : lesson-cockpit/review/<token>/index.html （その生徒のノートだけを埋め込む）

使い方
  python3 tools/review_notes.py build                     # 全部作り直す
  python3 tools/review_notes.py add  lesson.json          # レッスン後のノートを1枚足して build
  python3 tools/review_notes.py rotate Aさん              # Aさんのリンクを作り直す（古いリンクは消える）
  python3 tools/review_notes.py seed                      # 見本データ（仮名）を作り直す ※既存ノートは上書き

lesson.json の形（Geminiメモ等から作る。1レッスン＝1枚）
  {"student":"Aさん","date":"2026-12-14","title":"自己紹介","title_en":"Introducing yourself",
   "phrases":[{"jp":"…","kana":"…","en":"…"}],
   "grammar":{"point":"…","en":"…","ex":["…"]},
   "fixes":[{"wrong":"…","right":"…","why":"…"}],
   "homework":"…","quiz":[{"q":"…","a":"…"}],"comment":"…"}

生徒ページは他の生徒の名前・リンク・ノートを一切含まない（その人の分だけ埋め込む）。
公開ページは仮名・見本データのみ。実名の本体へ移すのは別手順。
"""
import json, secrets, shutil, sys, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "review_notes_src.json"
COCKPIT = ROOT / "lesson-cockpit"
OUT_DIR = COCKPIT / "review"
DATA_JS = COCKPIT / "review-notes-data.js"
BASE_URL = "https://yukitchy.github.io/booking-trends-board/lesson-cockpit/review/"


def new_token():
    # 推測できない長さ（約96bit）。URLに使える文字だけ
    return secrets.token_urlsafe(12).replace("-", "x").replace("_", "y")


def load():
    return json.loads(SRC.read_text(encoding="utf-8"))


def save(d):
    SRC.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


PAGE = """<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="referrer" content="no-referrer">
<title>{name} — Japanese review notes</title>
<meta property="og:title" content="Japanese review notes">
<meta property="og:description" content="Your notes from each lesson.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%232563eb'/%3E%3Crect x='14' y='12' width='36' height='42' rx='5' fill='%23fff'/%3E%3Cpath d='M21 24h22M21 32h22M21 40h14' stroke='%23ffe45c' stroke-width='5' stroke-linecap='round'/%3E%3C/svg%3E">
<script src="../../review-note-view.js"></script>
</head><body class="rn-student">
<main class="rn-page">
<header class="rn-head">
<div class="rn-brand"><span class="rn-mark" aria-hidden="true"></span>Japanese review notes</div>
<h1>{name}</h1>
<p class="rn-lead">One note after every lesson. Newest first — tap an older lesson to open it.<br><span lang="ja">毎回のレッスンのあとに1枚ずつ増えます。</span></p>
</header>
<div id="rn-notes"></div>
<footer class="rn-foot">This page is only for you. Please don't share the link.<br><span lang="ja">このページはあなた専用です。リンクは他の人に送らないでください。</span></footer>
</main>
<script>
const NOTES={notes};
RN.mount(document.getElementById("rn-notes"),NOTES,{{lang:"en"}});
</script>
</body></html>
"""


def build():
    d = load()
    studs = d["students"]
    # 生徒ページ：今ある token のディレクトリだけを残す
    OUT_DIR.mkdir(exist_ok=True)
    keep = {s["token"] for s in studs.values()}
    for p in OUT_DIR.iterdir():
        if p.is_dir() and p.name not in keep:
            shutil.rmtree(p)
    (OUT_DIR / "index.html").write_text(
        '<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">'
        '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Review notes</title></head>'
        '<body style="font-family:sans-serif;padding:40px 20px;color:#14265e;background:#fffdf4">'
        '<p>Please open the link your teacher sent you.<br>先生から届いたリンクを開いてください。</p></body></html>\n',
        encoding="utf-8")
    for name, s in studs.items():
        notes = sorted(s["notes"], key=lambda n: n["date"], reverse=True)
        page = OUT_DIR / s["token"]
        page.mkdir(exist_ok=True)
        js = json.dumps(notes, ensure_ascii=False).replace("</", "<\\/")
        (page / "index.html").write_text(PAGE.format(name=name, notes=js), encoding="utf-8")
    # 先生側データ
    teacher = {name: {"token": s["token"], "url": BASE_URL + s["token"] + "/",
                      "notes": sorted(s["notes"], key=lambda n: n["date"], reverse=True)}
               for name, s in studs.items()}
    DATA_JS.write_text("/* tools/review_notes.py build で生成。手で直さない（正本は tools/review_notes_src.json） */\n"
                       "window.REVIEW_NOTES=" + json.dumps(teacher, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"built {len(studs)} students, {sum(len(s['notes']) for s in studs.values())} notes")


def add(path):
    n = json.loads(Path(path).read_text(encoding="utf-8"))
    d = load()
    name = n.pop("student")
    s = d["students"].setdefault(name, {"token": new_token(), "notes": []})
    s["notes"] = [x for x in s["notes"] if x["date"] != n["date"]] + [n]  # 同じ日は差し替え
    save(d)
    build()


def rotate(name):
    d = load()
    d["students"][name]["token"] = new_token()
    save(d)
    build()
    print("new link:", BASE_URL + d["students"][name]["token"] + "/")


# ---------- 見本データ（仮名） ----------
SEED_SLOTS = {  # じゅぎょうログ見本の曜日（0=日）
    "Aさん": [1, 5], "Bさん": [1, 3], "Cさん": [2, 4], "Dさん": [3, 5], "Eさん": [1, 6], "Fさん": [2, 4, 0],
    "Gさん": [4], "Hさん": [6], "Iさん": [0], "Jさん": [3], "Kさん": [2], "Lさん": [5]}
SEED_END = {"Iさん": "2025-10-26", "Jさん": "2025-12-03"}


def P(jp, kana, en): return {"jp": jp, "kana": kana, "en": en}
def F(w, r, why): return {"wrong": w, "right": r, "why": why}
def Q(q, a): return {"q": q, "a": a}


SEED = {
 "Aさん": [
  dict(title="自己紹介", title_en="Introducing yourself",
       phrases=[P("はじめまして。Aです。", "はじめまして。えーです。", "Nice to meet you. I'm A."),
                P("しゅみは りょこうです。", "しゅみは りょこうです。", "My hobby is traveling."),
                P("よろしく おねがいします。", "よろしく おねがいします。", "Nice to meet you (please treat me well).")],
       grammar=dict(point="〇〇は △△です", en="Topic + は + noun + です = \"(As for) X, it is Y.\" は is written は but read \"wa\".",
                    ex=["わたしは がくせいです。", "しゅみは ゲームです。"]),
       fixes=[F("わたしわ Aです。", "わたしは Aです。", "The topic marker is written は (ha), even though you say \"wa\"."),
              F("しゅみは りょこうする。", "しゅみは りょこうです。", "After しゅみは, finish with a noun + です.")],
       homework="Write 3 sentences about yourself with 〇〇は △△です.",
       quiz=[Q("\"My hobby is games\" in Japanese?", "しゅみは ゲームです。"), Q("How is は read in わたしは?", "\"wa\"")],
       comment="Great start! Your pronunciation of よろしく was very natural."),
  dict(title="数字と時刻", title_en="Numbers and time",
       phrases=[P("いま なんじですか。", "いま なんじですか。", "What time is it now?"),
                P("くじ はんです。", "くじ はんです。", "It's half past nine."),
                P("よじに あいましょう。", "よじに あいましょう。", "Let's meet at four.")],
       grammar=dict(point="〜じ・〜ふん（時刻）", en="Hour + じ, minutes + ふん/ぷん. Watch the special ones: 4 = よじ, 7 = しちじ, 9 = くじ.",
                    ex=["しちじ じゅっぷん", "よじ はん"]),
       fixes=[F("よんじ", "よじ", "4 o'clock is always よじ, not よんじ."),
              F("きゅうじ", "くじ", "9 o'clock is くじ.")],
       homework="Say the time on your clock out loud 5 times a day (in Japanese!).",
       quiz=[Q("4:30 in Japanese?", "よじ はん"), Q("9:00 in Japanese?", "くじ")],
       comment="Numbers are getting faster. Keep practicing 4, 7 and 9."),
  dict(title="カタカナで たべもの", title_en="Food words in katakana",
       phrases=[P("コーヒーを ください。", "こーひーを ください。", "A coffee, please."),
                P("ラーメンが すきです。", "らーめんが すきです。", "I like ramen."),
                P("メニューを みせて ください。", "めにゅーを みせて ください。", "Please show me the menu.")],
       grammar=dict(point="ー（のばす音）", en="The long bar ー makes the vowel before it twice as long. コーヒー = ko-o-hi-i.",
                    ex=["ケーキ（けえき）", "ジュース（じゅうす）"]),
       fixes=[F("コヒー", "コーヒー", "Don't forget the long bar — it changes the sound length."),
              F("メニュ", "メニュー", "メニュー ends with a long sound.")],
       homework="Find 5 katakana words on a menu or package and read them.",
       quiz=[Q("Read this: ケーキ", "けーき (cake)"), Q("\"Juice\" in katakana?", "ジュース")],
       comment="Katakana reading is much better than last month!")],
 "Bさん": [
  dict(title="ライブの感想", title_en="Talking about a live concert",
       phrases=[P("すごく印象的でした。", "すごく いんしょうてきでした。", "It was really impressive."),
                P("また行きたいです。", "また いきたいです。", "I want to go again."),
                P("一番よかったのは最後の曲です。", "いちばん よかったのは さいごの きょくです。", "The best part was the last song.")],
       grammar=dict(point="〜のは △△です", en="Turn a phrase into a topic: よかったのは… = \"The thing that was good is…\".",
                    ex=["好きなのは フリーレンです。", "大変だったのは 帰りの電車です。"]),
       fixes=[F("印象的だった でした", "印象的でした", "Use only one past ending: 印象的でした."),
              F("また行くたいです", "また行きたいです", "〜たい attaches to the ます-stem: 行き＋たい.")],
       homework="Write 4 sentences about the live, using 〜のは at least once.",
       quiz=[Q("\"I want to go again\"", "また行きたいです。"), Q("Fix: 見るたい", "見たい")],
       comment="Your story had a clear beginning and end. Nice!"),
  dict(title="好きな場面を説明する", title_en="Describing a favorite scene",
       phrases=[P("主人公が泣く場面が好きです。", "しゅじんこうが なく ばめんが すきです。", "I like the scene where the main character cries."),
                P("セリフが心に残りました。", "せりふが こころに のこりました。", "The line stayed in my heart."),
                P("初めて見たとき、びっくりしました。", "はじめて みたとき、びっくりしました。", "When I first saw it, I was surprised.")],
       grammar=dict(point="動詞＋名詞（名詞をくわしくする）", en="Put a plain-form verb right before a noun to describe it: 泣く場面 = \"the scene where (someone) cries\".",
                    ex=["笑う場面", "初めて会った日"]),
       fixes=[F("泣きます場面", "泣く場面", "Use the plain form (泣く) before a noun, not ます."),
              F("見たのとき", "見たとき", "No の between a verb and とき.")],
       homework="Choose one scene from フリーレン and explain it in 5 sentences.",
       quiz=[Q("\"The scene where they laugh\"", "笑う場面"), Q("Fix: 会いました日", "会った日")],
       comment="You explained the feeling very well — now try longer sentences."),
  dict(title="〜たい・〜つもり", title_en="Want to / plan to",
       phrases=[P("週末は映画を見るつもりです。", "しゅうまつは えいがを みる つもりです。", "I plan to watch a movie this weekend."),
                P("日本に住みたいです。", "にほんに すみたいです。", "I want to live in Japan."),
                P("まだ決めていません。", "まだ きめていません。", "I haven't decided yet.")],
       grammar=dict(point="〜たい と 〜つもり", en="〜たい = a wish (want to). 辞書形＋つもり = a decided plan.",
                    ex=["行きたいです（願い）", "行くつもりです（予定）"]),
       fixes=[F("見たいつもりです", "見るつもりです", "Use the dictionary form before つもり."),
              F("決めないです", "まだ決めていません", "For \"not yet\", use まだ〜ていません.")],
       homework="Tell me 3 plans for next month with つもり.",
       quiz=[Q("Wish or plan? 行くつもり", "Plan"), Q("\"I haven't decided yet\"", "まだ決めていません。")],
       comment="Good difference between wish and plan. Use つもり more in conversation!")],
 "Cさん": [
  dict(title="「は」と「が」", title_en="は vs が",
       phrases=[P("だれが来ましたか。", "だれが きましたか。", "Who came?"),
                P("田中さんが来ました。", "たなかさんが きました。", "Tanaka-san came."),
                P("田中さんは先生です。", "たなかさんは せんせいです。", "Tanaka-san is a teacher.")],
       grammar=dict(point="は＝話題、が＝新しい情報", en="Question words (だれ・なに) take が, and the answer keeps が. は introduces what you're talking about.",
                    ex=["何が好きですか。— ラーメンが好きです。", "わたしは学生です。"]),
       fixes=[F("だれは来ましたか", "だれが来ましたか", "Question words never take は."),
              F("ねこは好きです（答えとして）", "ねこが好きです", "With 好き, the thing you like takes が.")],
       homework="Mock test page 12–13: circle every は and が and explain why.",
       quiz=[Q("___ が いますか。 (who)", "だれ"), Q("Choose: わたし(は/が) 学生です。", "は")],
       comment="Your accuracy on は/が went from 6/10 to 8/10. Well done."),
  dict(title="長音と促音", title_en="Long vowels and small っ",
       phrases=[P("おばさん / おばあさん", "おばさん / おばあさん", "aunt / grandmother"),
                P("きて / きって", "きて / きって", "come / stamp"),
                P("ちょっと待ってください。", "ちょっと まってください。", "Please wait a moment.")],
       grammar=dict(point="のばす・つまる で意味が変わる", en="A long vowel or a small っ is one full beat. Missing it changes the word.",
                    ex=["ビル（building）/ ビール（beer）", "かこ（past）/ かっこ（brackets）"]),
       fixes=[F("まてください", "まってください", "Hold one beat for the small っ."),
              F("おばさん（grandmother の意味で）", "おばあさん", "Grandmother has a long あ.")],
       homework="Listening drill: 20 pairs (track 7). Write which word you hear.",
       quiz=[Q("Beer: ビル or ビール?", "ビール"), Q("Stamp: きて or きって?", "きって")],
       comment="Your ears are improving — 17/20 in the drill."),
  dict(title="〜ようにする", title_en="Make an effort to …",
       phrases=[P("毎日単語を覚えるようにしています。", "まいにち たんごを おぼえるように しています。", "I make an effort to memorize words every day."),
                P("夜はスマホを見ないようにします。", "よるは すまほを みないように します。", "I'll try not to look at my phone at night."),
                P("早く寝るようにしてください。", "はやく ねるように してください。", "Please try to go to bed early.")],
       grammar=dict(point="辞書形／ない形＋ようにする", en="A habit you try to keep. 〜ようにしている = an ongoing effort.",
                    ex=["野菜を食べるようにしている。", "遅れないようにする。"]),
       fixes=[F("覚えるようにします毎日", "毎日覚えるようにします", "Time words usually come early in the sentence."),
              F("見ないようにしてる", "見ないようにしています", "Keep the polite form in the test.")],
       homework="50 words + write 3 sentences about your study habits with ようにしている.",
       quiz=[Q("\"I try not to be late\"", "遅れないようにしています。"), Q("Habit or one-time? 〜ようにしている", "Habit (ongoing effort)")],
       comment="N3 grammar is getting solid. Next: reading speed.")],
 "Dさん": [
  dict(title="報告の型", title_en="How to give a report at work",
       phrases=[P("結論から申し上げますと、", "けつろんから もうしあげますと、", "To start with the conclusion, …"),
                P("期限までに対応いたします。", "きげんまでに たいおう いたします。", "I'll handle it by the deadline."),
                P("念のため、確認させてください。", "ねんのため、かくにん させてください。", "Just to be sure, let me check.")],
       grammar=dict(point="結論 → 理由 → 次の行動", en="Japanese reports often start with the conclusion, then the reason, then the next action.",
                    ex=["結論から申し上げますと、間に合います。", "理由は二つあります。"]),
       fixes=[F("対応します（上司へ）", "対応いたします", "To a superior, いたします is more polite."),
              F("確認してもいいですか", "確認させていただけますか", "More natural and polite at work.")],
       homework="Write a 5-line report about this week's project using the conclusion-first form.",
       quiz=[Q("Polite form of します", "いたします"), Q("\"Just to be sure\"", "念のため")],
       comment="Very clear structure. Your keigo sounds natural now."),
  dict(title="相談の切り出し", title_en="Starting a consultation",
       phrases=[P("少しご相談したいことがあるのですが。", "すこし ごそうだん したいことが あるのですが。", "There's something I'd like to consult you about."),
                P("今、お時間よろしいでしょうか。", "いま、おじかん よろしいでしょうか。", "Do you have a moment now?"),
                P("お忙しいところすみません。", "おいそがしいところ すみません。", "Sorry to bother you when you're busy.")],
       grammar=dict(point="〜のですが（前置き）", en="Ending with 〜のですが softens the start and invites the listener to respond.",
                    ex=["お願いがあるのですが。", "質問があるのですが。"]),
       fixes=[F("相談がある。", "ご相談したいことがあるのですが。", "Soften with のですが when you start."),
              F("時間ありますか", "お時間よろしいでしょうか", "More polite for a superior.")],
       homework="Role-play script: ask your manager for a deadline extension.",
       quiz=[Q("Soft start: お願いが ___", "あるのですが"), Q("\"Do you have a moment?\" (polite)", "お時間よろしいでしょうか。")],
       comment="Good tone. Try to slow down a little at the start."),
  dict(title="謙譲語の使い分け", title_en="Humble verbs",
       phrases=[P("資料を拝見しました。", "しりょうを はいけん しました。", "I looked at the document."),
                P("明日、御社に伺います。", "あした、おんしゃに うかがいます。", "I'll visit your company tomorrow."),
                P("担当の者が申しておりました。", "たんとうの ものが もうして おりました。", "The person in charge was saying so.")],
       grammar=dict(point="見る→拝見する、行く→伺う、言う→申す", en="Humble verbs lower yourself (or your side) to show respect.",
                    ex=["拝見します", "伺います"]),
       fixes=[F("ご覧しました（自分が）", "拝見しました", "ご覧になる is for others; for yourself use 拝見する."),
              F("行きます（取引先へ）", "伺います", "Use 伺う when visiting a client.")],
       homework="Rewrite yesterday's email with 3 humble verbs.",
       quiz=[Q("Humble form of 見る", "拝見する"), Q("Humble form of 行く", "伺う")],
       comment="Only one mix-up today (ご覧/拝見). Excellent.")],
 "Eさん": [
  dict(title="駅で", title_en="At the station",
       phrases=[P("新宿まで いくらですか。", "しんじゅくまで いくらですか。", "How much is it to Shinjuku?"),
                P("この電車は 渋谷に 行きますか。", "このでんしゃは しぶやに いきますか。", "Does this train go to Shibuya?"),
                P("切符を 一枚 ください。", "きっぷを いちまい ください。", "One ticket, please.")],
       grammar=dict(point="〜に 行きます", en="に marks the destination. \"Go to Shibuya\" = 渋谷に行きます.",
                    ex=["駅に行きます。", "東京に行きました。"]),
       fixes=[F("渋谷を 行きますか", "渋谷に 行きますか", "Destination takes に, not を."),
              F("切符を 一つ", "切符を 一枚", "Flat things like tickets are counted with 枚.")],
       homework="Learn 10 travel phrases (list in the lesson chat).",
       quiz=[Q("\"Does this go to Ueno?\"", "これは上野に行きますか。"), Q("Counter for tickets", "枚（まい）")],
       comment="You asked the questions with confidence. Great for your trip!"),
  dict(title="店で注文", title_en="Ordering at a shop",
       phrases=[P("おすすめは 何ですか。", "おすすめは なんですか。", "What do you recommend?"),
                P("これを ふたつ ください。", "これを ふたつ ください。", "Two of these, please."),
                P("カードで 払えますか。", "かーどで はらえますか。", "Can I pay by card?")],
       grammar=dict(point="〜を ください", en="を marks the thing you want. Add a number after を: これを ふたつ ください.",
                    ex=["水を ください。", "これを ひとつ ください。"]),
       fixes=[F("これに ください", "これを ください", "The thing you order takes を."),
              F("カードを 払えますか", "カードで 払えますか", "Use で for the way you pay.")],
       homework="Order 3 things in Japanese at a café (or practice with the menu photo).",
       quiz=[Q("\"Water, please\"", "水を ください。"), Q("Pay by card: カード(を/で)", "で")],
       comment="を and に are much better than two weeks ago!"),
  dict(title="写真を お願いする", title_en="Asking someone to take a photo",
       phrases=[P("写真を 撮って もらえますか。", "しゃしんを とって もらえますか。", "Could you take a photo for us?"),
                P("ここを 押して ください。", "ここを おして ください。", "Please press here."),
                P("もう一枚 お願いします。", "もういちまい おねがいします。", "One more, please.")],
       grammar=dict(point="〜て もらえますか", en="A polite request: verb て-form + もらえますか = \"Could you … for me?\"",
                    ex=["撮って もらえますか。", "教えて もらえますか。"]),
       fixes=[F("撮る もらえますか", "撮って もらえますか", "Use the て-form before もらえますか."),
              F("もう一つ（写真）", "もう一枚", "Photos are flat → 枚.")],
       homework="Make 3 requests with 〜てもらえますか for your trip.",
       quiz=[Q("\"Could you teach me?\"", "教えて もらえますか。"), Q("\"One more (photo), please\"", "もう一枚 お願いします。")],
       comment="Perfect for sightseeing. Practice the て-form of 撮る.")],
 "Fさん": [
  dict(title="推しキャラ紹介", title_en="Introducing your favorite character",
       phrases=[P("推しは このキャラです。", "おしは このきゃらです。", "My favorite (oshi) is this character."),
                P("見た目より 性格が 好きです。", "みためより せいかくが すきです。", "I like the personality more than the looks."),
                P("育成に 時間を かけています。", "いくせいに じかんを かけています。", "I'm spending time leveling them up.")],
       grammar=dict(point="Aより Bが 〜", en="Comparison: Aより Bが好き = \"I like B more than A\".",
                    ex=["ゲームより アニメが好きです。", "夏より 冬が いいです。"]),
       fixes=[F("見た目は より 性格", "見た目より 性格", "No は before より."),
              F("育成を 時間を かけて", "育成に 時間を かけて", "Use に for what you spend time on.")],
       homework="Write a 6-sentence introduction of your oshi.",
       quiz=[Q("\"I like anime more than games\"", "ゲームより アニメが好きです。"), Q("時間を かける: what goes before に?", "The thing you spend time on")],
       comment="Your passion came through — great vocabulary!"),
  dict(title="ゲームの進捗", title_en="Talking about game progress",
       phrases=[P("今 ボスを 倒した ところです。", "いま ぼすを たおした ところです。", "I've just beaten the boss."),
                P("これから 攻略する ところです。", "これから こうりゃくする ところです。", "I'm about to start clearing it."),
                P("装備を 集めている ところです。", "そうびを あつめている ところです。", "I'm in the middle of collecting gear.")],
       grammar=dict(point="〜ところ（3つのタイミング）", en="辞書形＋ところ = about to / 〜ているところ = in the middle of / た形＋ところ = just did.",
                    ex=["食べる ところ", "食べている ところ", "食べた ところ"]),
       fixes=[F("倒すところです（もう倒した）", "倒したところです", "\"Just did\" uses the た-form."),
              F("集めるところ（今 している）", "集めているところ", "\"In the middle of\" uses ている.")],
       homework="Describe your game progress with all three ところ forms.",
       quiz=[Q("\"I've just eaten\"", "食べた ところです。"), Q("\"I'm about to leave\"", "出る ところです。")],
       comment="Three timings in one lesson — you handled it well."),
  dict(title="〜ために", title_en="In order to …",
       phrases=[P("強くなる ために 毎日 練習します。", "つよくなる ために まいにち れんしゅう します。", "I practice every day to get stronger."),
                P("イベントの ために 石を ためています。", "いべんとの ために いしを ためています。", "I'm saving gems for the event."),
                P("日本語の ゲームを する ために 漢字を 勉強します。", "にほんごの げーむを する ために かんじを べんきょう します。", "I study kanji to play games in Japanese.")],
       grammar=dict(point="辞書形／名詞の ＋ ために", en="Purpose: \"in order to\" / \"for\". Use with things you control.",
                    ex=["合格する ために", "旅行の ために"]),
       fixes=[F("強くなりたい ために", "強くなる ために", "Use the dictionary form, not 〜たい."),
              F("イベント ために", "イベントの ために", "Noun + の + ために.")],
       homework="5 sentences: why do you study Japanese? (use ために)",
       quiz=[Q("\"for the trip\"", "旅行の ために"), Q("Fix: 勝ちたい ために", "勝つ ために")],
       comment="Nice mix of game words and grammar. Keep it up!")],
 "Gさん": [
  dict(title="はじめての レッスン", title_en="Your first lesson",
       phrases=[P("こんにちは。", "こんにちは。", "Hello."),
                P("ありがとう ございます。", "ありがとう ございます。", "Thank you very much."),
                P("すみません。", "すみません。", "Excuse me / I'm sorry.")],
       grammar=dict(point="ひらがな あ〜こ", en="Today we learned the first 10 hiragana: あいうえお かきくけこ.",
                    ex=["あい（love）", "かき（persimmon）"]),
       fixes=[F("こんにちわ", "こんにちは", "The last sound is written は (read \"wa\")."),
              F("ありがとう ござます", "ありがとう ございます", "Don't drop the い in ございます.")],
       homework="Write あ〜こ 5 times each.",
       quiz=[Q("Read: かお", "kao (face)"), Q("\"Thank you very much\"", "ありがとう ございます。")],
       comment="Welcome! You learned 10 hiragana in one lesson. Ghibli Japanese is waiting!")],
 "Hさん": [
  dict(title="て形（グループ1）", title_en="Te-form (group 1 verbs)",
       phrases=[P("ごはんを 食べて、学校に 行きます。", "ごはんを たべて、がっこうに いきます。", "I eat and then go to school."),
                P("ちょっと 待って。", "ちょっと まって。", "Wait a moment."),
                P("音楽を 聞いて います。", "おんがくを きいて います。", "I'm listening to music.")],
       grammar=dict(point="う・つ・る → って、む・ぶ・ぬ → んで、く → いて", en="Group 1 verbs change by their last sound. 行く is special: 行って.",
                    ex=["待つ → 待って", "読む → 読んで", "書く → 書いて"]),
       fixes=[F("行いて", "行って", "行く is the exception: 行って."),
              F("読みて", "読んで", "む → んで.")],
       homework="て-form worksheet (both sides).",
       quiz=[Q("飲む → ?", "飲んで"), Q("行く → ?", "行って")],
       comment="Great job with the song trick for て-form!"),
  dict(title="数え方（枚・本）", title_en="Counters: 枚 and 本",
       phrases=[P("紙を 三枚 ください。", "かみを さんまい ください。", "Three sheets of paper, please."),
                P("ペンが 二本 あります。", "ぺんが にほん あります。", "There are two pens."),
                P("ビールを 一本 ください。", "びーるを いっぽん ください。", "One bottle of beer, please.")],
       grammar=dict(point="枚＝うすい物、本＝長い物", en="本 changes sound: いっぽん、にほん、さんぼん.",
                    ex=["シャツ 二枚", "かさ 三本（さんぼん）"]),
       fixes=[F("さんほん", "さんぼん", "3 + 本 = さんぼん."),
              F("ペンを 二枚", "ペンを 二本", "Pens are long → 本.")],
       homework="Count 10 things in your room with 枚 or 本.",
       quiz=[Q("1 pen", "いっぽん"), Q("2 T-shirts", "にまい")],
       comment="Counters are tricky — you're doing well."),
  dict(title="〜て ください", title_en="Please do …",
       phrases=[P("ゆっくり 話して ください。", "ゆっくり はなして ください。", "Please speak slowly."),
                P("もう一度 言って ください。", "もういちど いって ください。", "Please say it again."),
                P("ここに 名前を 書いて ください。", "ここに なまえを かいて ください。", "Please write your name here.")],
       grammar=dict(point="て形 ＋ ください", en="A polite request. Use the te-form you learned.",
                    ex=["見て ください", "来て ください"]),
       fixes=[F("話す ください", "話して ください", "Use the te-form before ください."),
              F("書きて ください", "書いて ください", "く → いて.")],
       homework="Make 5 classroom requests with 〜てください.",
       quiz=[Q("\"Please speak slowly\"", "ゆっくり 話して ください。"), Q("書く → ?", "書いて")],
       comment="Use もう一度 言ってください in class anytime!")],
 "Iさん": [
  dict(title="くだけた言い方", title_en="Casual speech with friends",
       phrases=[P("マジで？", "まじで？", "Seriously?"),
                P("めっちゃ 楽しかった。", "めっちゃ たのしかった。", "It was super fun."),
                P("週末 なにする？", "しゅうまつ なにする？", "What are you doing this weekend?")],
       grammar=dict(point="です・ます を取る", en="With friends, drop です/ます and use the plain form. Question: just raise your voice.",
                    ex=["行きますか → 行く？", "楽しいです → 楽しい"]),
       fixes=[F("マジですか（友達に）", "マジで？", "With friends, keep it casual."),
              F("楽しいだった", "楽しかった", "い-adjective past: い → かった.")],
       homework="Text a friend 3 casual messages about your weekend.",
       quiz=[Q("Casual: 食べますか", "食べる？"), Q("Past of 楽しい", "楽しかった")],
       comment="Thanks for all the lessons! Your casual Japanese sounds natural.")],
 "Jさん": [
  dict(title="台詞の聞き取り", title_en="Catching anime lines",
       phrases=[P("伏線が 回収された。", "ふくせんが かいしゅう された。", "The foreshadowing paid off."),
                P("演出が 細かい。", "えんしゅつが こまかい。", "The direction is detailed."),
                P("作画が 神だった。", "さくがが かみだった。", "The animation was amazing.")],
       grammar=dict(point="〜された（受け身）", en="Passive: something was done. 回収する → 回収された.",
                    ex=["発表された", "公開された"]),
       fixes=[F("回収した（伏線が）", "回収された", "The foreshadowing is the subject → passive."),
              F("作画が 神です（過去）", "作画が 神だった", "Talking about an episode you watched → past.")],
       homework="Shadow one episode (5 minutes) and note 5 new words.",
       quiz=[Q("Passive of 公開する", "公開される"), Q("\"The direction is detailed\"", "演出が 細かい。")],
       comment="Thank you for two great years. Your listening is at native speed now.")],
 "Kさん": [
  dict(title="お礼メール", title_en="Thank-you emails",
       phrases=[P("先日は ありがとうございました。", "せんじつは ありがとうございました。", "Thank you for the other day."),
                P("大変 勉強になりました。", "たいへん べんきょうに なりました。", "I learned a lot."),
                P("今後とも よろしくお願いいたします。", "こんごとも よろしくおねがい いたします。", "I look forward to working with you.")],
       grammar=dict(point="お礼メールの型", en="Thanks → what was good (specific) → closing phrase.",
                    ex=["先日は〜ありがとうございました。", "今後ともよろしくお願いいたします。"]),
       fixes=[F("ありがとうございます（先日の件）", "ありがとうございました", "For something finished, use the past form."),
              F("よろしくお願いします（取引先）", "よろしくお願いいたします", "More formal for clients.")],
       homework="Write a thank-you email to a client (5 lines).",
       quiz=[Q("\"Thank you for the other day\"", "先日はありがとうございました。"), Q("Formal closing", "今後ともよろしくお願いいたします。")],
       comment="Good structure. Add one specific detail to sound sincere."),
  dict(title="承知しました", title_en="Saying \"understood\" politely",
       phrases=[P("承知しました。", "しょうち しました。", "Understood (polite)."),
                P("かしこまりました。", "かしこまりました。", "Certainly (very polite, to customers)."),
                P("恐縮ですが、", "きょうしゅく ですが、", "I'm sorry to trouble you, but …")],
       grammar=dict(point="了解しました と 承知しました", en="了解しました can sound casual to superiors. Use 承知しました at work.",
                    ex=["承知しました。明日までに送ります。", "恐縮ですが、ご確認ください。"]),
       fixes=[F("了解です（上司へ）", "承知しました", "Safer and more polite at work."),
              F("恐縮けど", "恐縮ですが", "Keep the polite ですが.")],
       homework="Reply to 3 sample emails using 承知しました / 恐縮ですが.",
       quiz=[Q("Polite \"understood\"", "承知しました"), Q("\"Sorry to trouble you, but…\"", "恐縮ですが、")],
       comment="Business tone is getting natural."),
  dict(title="念のため", title_en="Just to be safe",
       phrases=[P("念のため、資料を添付します。", "ねんのため、しりょうを てんぷ します。", "Just in case, I'm attaching the document."),
                P("念のため ご確認ください。", "ねんのため ごかくにん ください。", "Please check, just to be sure."),
                P("拝見しました。", "はいけん しました。", "I have read it.")],
       grammar=dict(point="念のため（クッション言葉）", en="Softens a request so it doesn't sound like you doubt the other person.",
                    ex=["念のため、もう一度お送りします。", "念のため、日程を確認させてください。"]),
       fixes=[F("確認してください（取引先）", "念のためご確認ください", "Adding 念のため sounds softer."),
              F("見ました（メール）", "拝見しました", "Humble verb for reading their email.")],
       homework="Rewrite this week's 2 emails with 念のため and 拝見しました.",
       quiz=[Q("\"Just in case, I'll attach it\"", "念のため、添付します。"), Q("Humble \"I read it\"", "拝見しました")],
       comment="Very professional emails now. Next: phone calls.")],
 "Lさん": [
  dict(title="〜ものの", title_en="Although …",
       phrases=[P("申し込んだものの、まだ準備していない。", "もうしこんだものの、まだ じゅんび していない。", "Although I applied, I haven't prepared yet."),
                P("頭では分かっているものの、", "あたまでは わかっている ものの、", "Although I understand it in my head, …"),
                P("始めたものの、続かなかった。", "はじめたものの、つづかなかった。", "I started it, but couldn't keep going.")],
       grammar=dict(point="普通形＋ものの", en="\"Although A (is true), B (doesn't follow as expected).\" Written / formal tone.",
                    ex=["買ったものの、使っていない。", "合格したものの、不安だ。"]),
       fixes=[F("申し込みますものの", "申し込んだものの", "Use the plain form before ものの."),
              F("ものの、うれしい（予想どおり）", "ので、うれしい", "ものの needs a contrast.")],
       homework="N2 grammar: 30 questions (ものの / にもかかわらず).",
       quiz=[Q("Fix: 行きますものの", "行ったものの / 行くものの"), Q("Does ものの show contrast or reason?", "Contrast")],
       comment="Your N2 accuracy is 85% — very close to the pass line."),
  dict(title="〜にしては／〜わりに", title_en="For (someone/something) …",
       phrases=[P("初めてにしては 上手だ。", "はじめてにしては じょうずだ。", "You're good for a first-timer."),
                P("値段のわりに おいしい。", "ねだんのわりに おいしい。", "It's tasty for the price."),
                P("年のわりに 若く見える。", "としのわりに わかく みえる。", "They look young for their age.")],
       grammar=dict(point="にしては と わりに", en="にしては: for a specific case. わりに: for a degree (price, age, etc.).",
                    ex=["子どもにしては 背が高い。", "勉強したわりに 点が低い。"]),
       fixes=[F("値段にしては（程度）", "値段のわりに", "For a degree/amount, わりに is more natural."),
              F("初めてのわりに", "初めてにしては", "For one specific case, にしては.")],
       homework="Write 5 sentences comparing にしては and わりに.",
       quiz=[Q("\"Tasty for the price\"", "値段のわりに おいしい。"), Q("\"Good for a first time\"", "初めてにしては 上手だ。")],
       comment="Good feel for the nuance. Keep reading for speed."),
  dict(title="〜次第", title_en="As soon as … / depends on …",
       phrases=[P("決まり次第、連絡します。", "きまりしだい、れんらく します。", "I'll contact you as soon as it's decided."),
                P("結果次第で 予定を変えます。", "けっかしだいで よていを かえます。", "Depending on the result, I'll change the plan."),
                P("到着次第 お知らせください。", "とうちゃくしだい おしらせ ください。", "Please let me know as soon as you arrive.")],
       grammar=dict(point="ます形の語幹＋次第／名詞＋次第", en="Stem + 次第 = as soon as. Noun + 次第 = depends on.",
                    ex=["分かり次第", "天気次第"]),
       fixes=[F("決まる次第", "決まり次第", "Use the ます-stem: 決まり＋次第."),
              F("結果次第に", "結果次第で", "\"Depending on\" takes で.")],
       homework="Mock test reading section 2 (time yourself: 20 min).",
       quiz=[Q("\"As soon as I know\"", "分かり次第"), Q("\"Depends on the weather\"", "天気次第")],
       comment="Last grammar block of N2 done. Next: reading speed drills.")],
}


def seed():
    end = dt.date(2026, 12, 14)
    old = load() if SRC.exists() else {"students": {}}
    out = {"students": {}}
    for name, notes in SEED.items():
        last = dt.date.fromisoformat(SEED_END.get(name, end.isoformat()))
        dows = SEED_SLOTS[name]
        dates, d = [], last
        while len(dates) < len(notes):
            if (d.isoweekday() % 7) in dows:
                dates.append(d.isoformat())
            d -= dt.timedelta(days=1)
        dates.reverse()  # 古い順にノートを当てる
        tok = old["students"].get(name, {}).get("token") or new_token()
        out["students"][name] = {"token": tok, "notes": [dict(n, date=dates[i]) for i, n in enumerate(notes)]}
    save(out)
    build()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    {"build": lambda: build(), "seed": lambda: seed(),
     "add": lambda: add(sys.argv[2]), "rotate": lambda: rotate(sys.argv[2])}[cmd]()
