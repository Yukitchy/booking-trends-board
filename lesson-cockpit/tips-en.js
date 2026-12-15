/* 教え方チップスの「生徒向け英語版」データ（1枚ペラ画像の中身）
   キーは TIPS の id。ここに1件あるチップスだけ「英語1枚画像」ボタンが出る。
   宛名・授業日・生徒名は入れない（どの生徒にも渡せる汎用の事実だけ）。
   項目：
     title   … 文法の見出し（日本語のまま）
     heading … 英語の見出し
     level   … 目安レベル
     summary … 1〜2文の要約（英語）
     items   … 形ごとの説明。jp / read（読み）/ key（ひとことで）/ gist（説明）/ form（つなぎ方）/ who（主語の条件・任意）
                diagram（任意）: {type:"sign",text:"会議中"} 札 / {type:"bar"} ずっと / {type:"dot",at:0.6} 期間中の1点 / {type:"double"} 2本同時
                ex: [日本語, 英訳]
     mistakes … [×の文, ○の文, 理由（英語）]
     check    … 見分け方（質問の順番）: [質問, 答え] の配列
     notes    … 補足（英語）
     quiz     … [問題文（　）入り, 英訳ヒント, 答え, 理由（英語）]
     choices  … 穴埋めの選択肢 */
window.TIPS_EN = {
"chu-aida-nagara": {
  title: "〜中 / 〜間 / 〜間に / 〜ながら",
  heading: "Saying “during” and “while” in Japanese",
  level: "JLPT N4–N3",
  summary: "Four patterns that all translate as “during” or “while”. Choose by asking: is it a label, the whole time, one moment inside the time, or one person doing two things at once?",
  items: [
    { jp: "〜中", read: "chū", key: "A status label", gist: "Something is in progress right now, like a sign on a door.", form: "Noun + 中", who: "Nouns only (会議中, 電話中, 授業中)",
      diagram: { type: "sign", text: "会議中" }, ex: ["今、電話中です。", "I'm on the phone right now."] },
    { jp: "〜間", read: "aida", key: "The whole time", gist: "Something continues for the whole period.", form: "V-ている / Noun の + 間", who: "Two different people are OK",
      diagram: { type: "bar" }, ex: ["子どもが寝ている間、本を読んでいた。", "I was reading the whole time the kids were asleep."] },
    { jp: "〜間に", read: "aida ni", key: "One moment inside the time", gist: "Something happens once, at some point within the period.", form: "V-ている / Noun の + 間に", who: "Two different people are OK",
      diagram: { type: "dot", at: 0.58 }, ex: ["子どもが寝ている間に、買い物に行った。", "I went shopping while the kids were asleep."] },
    { jp: "〜ながら", read: "nagara", key: "Two actions at once", gist: "One person does two things at the same time. The main action comes last.", form: "V-ます stem + ながら", who: "Same person only",
      diagram: { type: "double" }, ex: ["音楽を聞きながら勉強する。", "I study while listening to music."] }
  ],
  mistakes: [
    ["母が料理しながら、私はテレビを見た。", "母が料理している間、私はテレビを見ていた。", "Two different people, so ながら does not work. Use 間."],
    ["子どもが寝ている間、買い物に行った。", "子どもが寝ている間に、買い物に行った。", "Going shopping is one action inside the time. Use 間に."],
    ["食べる中です。", "食事中です。／今、食べています。", "中 attaches to nouns only."]
  ],
  check: [
    ["Is it one person doing two things at once?", "ながら"],
    ["Does it last the whole period?", "間"],
    ["Does it happen once inside the period?", "間に"],
    ["Is it a noun label like “in a meeting”?", "中"]
  ],
  notes: [
    "中 has two readings. ちゅう = in progress (会議中). じゅう = all through (一日中 all day long, 世界中 all over the world).",
    "今週中に (こんしゅうちゅうに) = sometime within this week.",
    "At advanced level, ながら(も) can also mean “although” (残念ながら = unfortunately). That is a different use."
  ],
  choices: ["中", "間", "間に", "ながら"],
  quiz: [
    ["電話（　）なので、あとでかけ直します。", "I'm on the phone, so I'll call you back later.", "中", "A label for “in progress”."],
    ["夏休みの（　）、ずっとアルバイトをしていた。", "I worked part-time the whole summer break.", "間", "It lasts the whole time."],
    ["夏休みの（　）、運転免許を取りたい。", "I want to get my driver's license during the summer break.", "間に", "Done once inside the period."],
    ["歩き（　）スマホを見るのは危ない。", "Looking at your phone while walking is dangerous.", "ながら", "One person, two actions at once."],
    ["弟が寝ている（　）、ケーキを全部食べた。", "I ate the whole cake while my brother was asleep.", "間に", "Two people, and one action."]
  ]
}
};
