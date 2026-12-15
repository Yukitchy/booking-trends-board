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
"ikimasen-itteimasen": {
  title: "〜ません / 〜ていません", heading: "“I won't” vs “I haven't been”", level: "JLPT N5–N4",
  summary: "〜ません is a decision about the future. 〜ていません describes your current state. With 最近は (recently), always use 〜ていません.",
  items: [
    { jp: "〜ません", read: "masen", key: "I won't / I don't (decision)", gist: "A decision or a regular habit you are stating.", form: "V-ます stem + ません", ex: ["明日は行きません。", "I won't go tomorrow."] },
    { jp: "〜ていません", read: "te imasen", key: "I haven't / I'm not doing", gist: "Your current state, or what has not been happening recently.", form: "V-て + いません", ex: ["最近は行っていません。", "I haven't been going recently."] },
    { jp: "まだ〜ていません", read: "mada … te imasen", key: "Not yet", gist: "まだ always pairs with 〜ていません.", form: "まだ + V-て + いません", ex: ["まだ食べていません。", "I haven't eaten yet."] }
  ],
  mistakes: [["最近は行きません。", "最近は行っていません。", "最近は describes a current state, so use 〜ていません."], ["まだ食べません。", "まだ食べていません。", "まだ never pairs with 〜ません."]],
  check: [["Is it a decision about the future?", "〜ません"], ["Is it your current state or recent habit?", "〜ていません"], ["Does the sentence start with まだ?", "〜ていません"]],
  notes: ["知りません (I don't know) is an exception: never say 知っていません."],
  choices: ["ません", "ていません"],
  quiz: [["最近、ジムに行っ（　）。", "I haven't been to the gym recently.", "ていません", "Recent state."], ["今日は疲れたので行き（　）。", "I'm tired today, so I won't go.", "ません", "A decision."], ["映画はまだ見（　）。", "I haven't seen the movie yet.", "ていません", "まだ + 〜ていません."]]
},
"ta-koto-ga-aru": {
  title: "〜たことがある / 〜たことがない", heading: "Talking about experience", level: "JLPT N4",
  summary: "Put a past verb in a box called こと to talk about experience: 〜たことがある = have done before, 〜たことがない = have never done.",
  items: [
    { jp: "〜たことがある", read: "ta koto ga aru", key: "Have done before", gist: "The experience exists in your life so far.", form: "V-た + ことがある", ex: ["アメリカでライブをしたことがありますか。", "Have you ever played a concert in America?"] },
    { jp: "〜たことがない", read: "ta koto ga nai", key: "Have never done", gist: "No such experience yet. まだ makes it natural.", form: "まだ + V-た + ことがない", ex: ["まだ行ったことがない。", "I've never been."] },
    { jp: "聞いたことがある", read: "kiita koto ga aru", key: "Have heard of", gist: "The verb is the experience: 聞いた = heard of it, 来た = have come here.", form: "V-た + ことがある", ex: ["その名前、聞いたことがある。", "I've heard that name before."] }
  ],
  mistakes: [["昨日、寿司を食べたことがある。", "昨日、寿司を食べた。", "Do not use ことがある with a fixed time like 昨日."]],
  check: [["Are you talking about experience, not a fixed time?", "〜たことがある / ない"], ["Is there a fixed time like 昨日 or 先週?", "Use plain past 〜た"]],
  notes: ["You can add 一度 / 二度: 一度行ったことがある = I've been once."],
  choices: ["たことがある", "たことがない", "た"],
  quiz: [["富士山に登っ（　）。", "I have climbed Mt. Fuji.", "たことがある", "Experience."], ["納豆はまだ食べ（　）。", "I have never eaten natto.", "たことがない", "No experience yet."], ["昨日、映画を見（　）。", "I watched a movie yesterday.", "た", "Fixed time, plain past."]]
},
"tai-tagatteiru": {
  title: "〜たい / 〜たがっている", heading: "Whose wish is it?", level: "JLPT N4",
  summary: "〜たい is only for your own wishes. For other people, describe how they look: 〜たがっている. The one exception is asking: 〜たいですか.",
  items: [
    { jp: "〜たい", read: "tai", key: "My own wish", gist: "Use it for yourself, or when asking the person directly.", form: "V-ます stem + たい", ex: ["私はライブに行きたい。", "I want to go to the concert."] },
    { jp: "〜たがっている", read: "tagatte iru", key: "Someone else's wish", gist: "You cannot see inside other people's hearts, so describe the outward sign.", form: "V-ます stem + たがっている", ex: ["娘さんはライブに行きたがっている。", "My daughter wants to go to the concert."] },
    { jp: "〜たいですか", read: "tai desu ka", key: "Asking directly", gist: "Fine when you ask the person themselves.", form: "V-ます stem + たいですか", ex: ["何が食べたいですか。", "What do you want to eat?"] }
  ],
  mistakes: [["彼は水を飲またがっている。", "彼は水を飲みたがっている。", "飲む → 飲み (ます-stem), then たがっている."], ["田中さんは寿司が食べたいです。(reporting)", "田中さんは寿司を食べたがっています。", "Reporting someone else's wish takes 〜たがっている."]],
  check: [["Is it your own wish?", "〜たい"], ["Are you reporting someone else's wish?", "〜たがっている"], ["Are you asking the person directly?", "〜たいですか"]],
  notes: ["Even for close family, 〜たがっている is the natural choice when reporting."],
  choices: ["たい", "たがっている"],
  quiz: [["弟はゲームをし（　）。", "My brother wants to play games.", "たがっている", "Someone else's wish."], ["私は新しいパソコンが買（　）。", "I want to buy a new computer.", "いたい", "Your own wish: 買いたい."], ["彼女は水を飲み（　）。", "She wants to drink water.", "たがっている", "Someone else's wish."]]
},
"te-moraemasu": {
  title: "〜てもらえますか", heading: "Asking for a favour politely", level: "JLPT N4",
  summary: "Requests use the potential form: 〜てもらえますか (could I receive…?). 〜てもらいますか is not a request at all.",
  items: [
    { jp: "〜てもらえますか", read: "te moraemasu ka", key: "Polite request", gist: "Asking whether it is possible makes it a polite request. Do not drop the え.", form: "V-て + もらえますか", ex: ["少し待ってもらえますか。", "Could you wait a moment?"] },
    { jp: "〜ていただけますか", read: "te itadakemasu ka", key: "Extra polite", gist: "For superiors, shops and formal situations.", form: "V-て + いただけますか", ex: ["写真を撮っていただけますか。", "Could you take a photo for me?"] },
    { jp: "〜てくれる？", read: "te kureru", key: "Casual, for friends", gist: "Short form used with friends and family.", form: "V-て + くれる？", ex: ["ちょっと待ってくれる？", "Can you wait a sec?"] }
  ],
  mistakes: [["少し待ってもらいますか。", "少し待ってもらえますか。", "Requests need the potential もらえます, with え."]],
  check: [["Is it a request?", "〜てもらえますか"], ["Is it a shop or a superior?", "〜ていただけますか"], ["Is it a friend?", "〜てくれる？"]],
  notes: ["〜てくれますか also works as a request, but 〜てもらえますか is a little more polite."],
  choices: ["もらえます", "いただけます", "くれる"],
  quiz: [["窓を開けて（　）か。", "Could you open the window?", "もらえます", "Standard polite request."], ["店員さんに：袋に入れて（　）か。", "Could you put it in a bag? (to staff)", "いただけます", "Extra polite for staff."], ["友達に：ちょっと待って（　）？", "Can you wait a sec? (to a friend)", "くれる", "Casual form."]]
},
"aru-iru": {
  title: "ある / いる", heading: "There is: things vs living things", level: "JLPT N5",
  summary: "People and animals take いる. Things and plants take ある. The place takes に, and what exists takes が.",
  items: [
    { jp: "〜に〜がいる", read: "ni … ga iru", key: "People and animals", gist: "Living things that move on their own.", form: "Place に + person/animal が + いる", ex: ["ドンキの中に観光客がいました。", "There were tourists inside Don Quijote."] },
    { jp: "〜に〜がある", read: "ni … ga aru", key: "Things", gist: "Objects, plants, buildings — also robots and dolls.", form: "Place に + thing が + ある", ex: ["駅の前にコンビニがある。", "There is a convenience store in front of the station."] },
    { jp: "〜は〜にある／いる", read: "wa … ni aru/iru", key: "Saying where something is", gist: "When the thing is the topic, answer with its place.", form: "Thing は + place に + ある／いる", ex: ["トイレは2階にあります。", "The toilet is on the second floor."] }
  ],
  mistakes: [["ドンキの中で観光客があります。", "ドンキの中に観光客がいました。", "People take いる, and the place takes に, not で."]],
  check: [["Is it a person or an animal?", "いる"], ["Is it a thing, plant or building?", "ある"]],
  notes: ["Existence takes に; actions take で. 店の中に人がいます (existence) vs 店の中で買います (action)."],
  choices: ["います", "あります"],
  quiz: [["教室に学生が（　）。", "There are students in the classroom.", "います", "People take いる."], ["冷蔵庫にビールが（　）。", "There is beer in the fridge.", "あります", "Things take ある."], ["庭に犬が（　）。", "There is a dog in the garden.", "います", "Animals take いる."]]
},
"goka-gokakan": {
  title: "5日 / 5日間", heading: "A date vs a length of time", level: "JLPT N5–N4",
  summary: "5日 is a point on the calendar (the 5th). 5日間 is a length (for five days). Lengths take 間.",
  items: [
    { jp: "5日", read: "itsuka", key: "The date (the 5th)", gist: "A point on the calendar.", form: "Day number + 日", ex: ["5日に大阪へ行きます。", "I'm going to Osaka on the 5th."] },
    { jp: "5日間", read: "itsukakan", key: "For five days", gist: "A length of time. If English has 'for', add 間.", form: "Number + 日間", ex: ["大阪に5日間います。", "I'll be in Osaka for five days."] },
    { jp: "3時 / 3時間", read: "sanji / sanjikan", key: "Same pattern with hours", gist: "3時 is 3 o'clock (a point); 3時間 is three hours (a length).", form: "Number + 時 / 時間", ex: ["3時間勉強しました。", "I studied for three hours."] }
  ],
  mistakes: [["大阪に5日います。", "大阪に5日間います。", "A length of time needs 間."]],
  check: [["Is it a point on the calendar or clock?", "5日 / 3時"], ["Is it a length (for …)?", "5日間 / 3時間"]],
  notes: ["1日 reads ついたち for the date and いちにち for one day. 1週間 and 1か月 are lengths even without 間."],
  choices: ["日", "日間", "時間"],
  quiz: [["東京に3（　）います。", "I'll be in Tokyo for three days.", "日間", "A length."], ["3（　）に東京へ行きます。", "I'm going to Tokyo on the 3rd.", "日", "A date."], ["映画は2（　）でした。", "The movie was two hours long.", "時間", "A length in hours."]]
},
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
