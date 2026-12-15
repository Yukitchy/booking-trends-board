# じゅぎょうログ mini版（実名）＋復習ノート

公開の `lesson-cockpit/`（仮名・見本）と同じ画面を、mini の実データで動かす仕組み。
このフォルダはコードだけで、実名のデータは入っていない。

| どこ | 何 |
|---|---|
| mini `~/jugyo-log/data/notes.json` | 復習ノートの正本（実名・mini だけ） |
| mini `~/jugyo-log/site/` | 先生側の画面（build_site.py が作る・mini だけ） |
| mini `http://100.89.16.80:8898/` | 先生側。LaunchAgent `jp.yuuki.jugyo-log`、Tailscale の IP にだけ bind |
| GitHub `lesson-notes/<id>/` | 生徒用ページ。中身は暗号化、鍵はリンクの `#k=` 以降だけ |
| VM `gemini_note.py` | Geminiメモ → ノート下書き → mini（毎朝、文字起こし橋渡しのあと） |

流れ：レッスン → Geminiメモ → `gemini_note.py` が下書きを作って mini へ（生徒には見えない）
→ mini のじゅぎょうログ「復習ノート」で確認OK → 生徒用リンクを発行（1回だけ）→ 以後は確認OKのたびに同じリンクの中身が増える。

- 予定・生徒一覧は mini の生徒カルテ（`~/student-karte/index.html`）のスナップショットから読む。
- 生徒ページに入るのは status=ok のノートだけ。`check`（確認メモ）と `source` は先生側だけ。
- 更新：mini で `bash ~/booking-trends-board/tools/jugyo_mini/deploy.sh`
