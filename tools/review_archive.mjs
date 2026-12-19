#!/usr/bin/env node
// 生徒の復習アーカイブ（案1 続きノート帳）— 合言葉つき暗号化ページを作る。
//
//   node tools/review_archive.mjs <非公開の生徒フォルダ>
//
// 非公開の生徒フォルダ（リポジトリの外。例 ~/workspace/lesson-memo-db/review-archive/robert-walker/）
//   config.json   {token, salt(base64), passphrase, iterations}   ← 合言葉はここだけ。リポジトリに入れない
//   student.json  {name, title, title_en, start, default_lang?}
//                 default_lang "ja"／"en" を付けると、あ＝日本語本文／EN＝英語本文の言語切り替えになり、
//                 開いた瞬間はその言語で表示され、初回だけ右上ボタンから切り替え案内の吹き出しが出る。
//                 英会話回（生徒が日本人）は "ja"、日本語初心者回は "en" を選ぶ。無ければ従来形
//                 （あ＝ふりがな／EN＝英語訳を全部開く、日本語本文デフォルト）。
//   next.html     「次のレッスンで聞きたいこと」ブロック（毎回差し替え）
//   note.css      ノートの見た目
//   lessons/<YYYY-MM-DD>/meta.json, body.html, audio/<n>.mp3
//
// マスターアクセス：生徒フォルダの親にある master.json {passphrase, salt, iterations}
// （リポジトリ外・ユウキ専用）で、この生徒の内容鍵を包んだ d/master.bin を追加する。
// ユウキはマスター合言葉を一度入れれば、どの生徒ページも生徒合言葉なしで開ける。
// 秘密リンク（2026-12-19 ユウキ決定）：生徒には notes/<token>/#k=<linkKey> の形で渡し、
// パスワード入力なしで開ける。linkKey は推測できない長い乱数で config.json だけに置き、
// 内容鍵を linkKey 由来の鍵で包んだ d/link.bin を追加する。# 以降はサーバーへ送られない。
// 合言葉入力とマスターは予備の入口として残す（既存リンク・既存端末を壊さない）。
// linkKey/linkSalt が config に無ければ生成して config.json へ書き戻す（再生成で変わらない）。
// 出力：notes/<token>/index.html（合言葉の入力画面＋表示プログラム。生徒名なし）
//       notes/<token>/d/*.bin       （AES-GCM で暗号化した中身。読める文は残らない）
// ハイライト必須：読み物本文の重要表現・文法には <span class="mk">…</span> を付ける。
// 日本語レッスンは日本語本文、英会話レッスンは英語本文と日本語訳の対応部分の両方。
// default_lang 付き（言語切り替え）では、どちらの言語で開いてもハイライトが残るよう両言語に付ける。
// 今日の表現・文法チップに出した表現は、本文に出てくる箇所へ必ず付ける（2026-12-16 ユウキ指摘）。
// 1回分を足すときは lessons/ に日付フォルダを足して、next.html を差し替えて、もう一度実行するだけ。
// URL と合言葉は変わらない。
import fs from "node:fs";
import path from "node:path";
import { webcrypto as wc } from "node:crypto";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const SRC = path.resolve(process.argv[2] || "");
if (!process.argv[2] || !fs.existsSync(path.join(SRC, "config.json"))) {
  console.error("usage: node tools/review_archive.mjs <private student dir>");
  process.exit(1);
}
const rd = (p) => fs.readFileSync(path.join(SRC, p), "utf8");
const cfg = JSON.parse(rd("config.json"));
const stu = JSON.parse(rd("student.json"));
const OUT = path.join(ROOT, "notes", cfg.token);
const D = path.join(OUT, "d");
fs.rmSync(D, { recursive: true, force: true });
fs.mkdirSync(D, { recursive: true });

const masterPath = path.join(SRC, "..", "master.json");
if (!fs.existsSync(masterPath)) {
  console.error("master.json が無い: " + masterPath + "（マスターアクセス用。生徒フォルダの親に置く）");
  process.exit(1);
}
const master = JSON.parse(fs.readFileSync(masterPath, "utf8"));
async function deriveKey(passphrase, saltB64, iterations, usages) {
  const base = await wc.subtle.importKey("raw", new TextEncoder().encode(passphrase), "PBKDF2", false, ["deriveKey"]);
  return wc.subtle.deriveKey(
    { name: "PBKDF2", salt: Buffer.from(saltB64, "base64"), iterations, hash: "SHA-256" },
    base, { name: "AES-GCM", length: 256 }, true, usages);
}
if (!cfg.linkKey || !cfg.linkSalt) {
  cfg.linkKey = Buffer.from(wc.getRandomValues(new Uint8Array(27))).toString("base64url");
  cfg.linkSalt = Buffer.from(wc.getRandomValues(new Uint8Array(16))).toString("base64");
  fs.writeFileSync(path.join(SRC, "config.json"), JSON.stringify(cfg, null, 2) + "\n");
  console.log("linkKey を生成して config.json へ保存（秘密リンク用・公開しない）");
}
const key = await deriveKey(cfg.passphrase, cfg.salt, cfg.iterations, ["encrypt"]);
async function enc(file, bytes, k = key) {
  const iv = wc.getRandomValues(new Uint8Array(12));
  const ct = new Uint8Array(await wc.subtle.encrypt({ name: "AES-GCM", iv }, k, bytes));
  const out = new Uint8Array(12 + ct.length);
  out.set(iv); out.set(ct, 12);
  fs.writeFileSync(path.join(D, file), out);
}
// 内容鍵そのものをマスター鍵で包む（マスター合言葉で開ける第二の入口）
const masterKey = await deriveKey(master.passphrase, master.salt, master.iterations, ["encrypt"]);
await enc("master.bin", new Uint8Array(await wc.subtle.exportKey("raw", key)), masterKey);
// 内容鍵を秘密リンクの鍵で包む（#k=linkKey のリンクを持っている生徒だけが入力なしで開ける）
const linkKey = await deriveKey(cfg.linkKey, cfg.linkSalt, cfg.iterations, ["encrypt"]);
await enc("link.bin", new Uint8Array(await wc.subtle.exportKey("raw", key)), linkKey);
const te = (s) => new TextEncoder().encode(s);

const ids = fs.readdirSync(path.join(SRC, "lessons")).filter((x) => /^\d{4}-\d{2}-\d{2}$/.test(x)).sort().reverse();
const entries = [];
for (const id of ids) {
  const dir = path.join("lessons", id);
  const meta = JSON.parse(rd(path.join(dir, "meta.json")));
  const audio = fs.existsSync(path.join(SRC, dir, "audio"))
    ? fs.readdirSync(path.join(SRC, dir, "audio")).filter((f) => f.endsWith(".mp3")).map((f) => +f.replace(".mp3", "")).sort((a, b) => a - b)
    : [];
  for (const n of audio) await enc(`${id}-a${n}.bin`, fs.readFileSync(path.join(SRC, dir, "audio", `${n}.mp3`)));
  const body = rd(path.join(dir, "body.html"));
  if (!body.includes('class="mk"')) console.error(`警告: ${id} の本文にハイライト（class="mk"）が無い。重要表現へ付けてから再実行すること`);
  await enc(`${id}.bin`, te(JSON.stringify({ body, audio })));
  entries.push(meta);
}
const css = rd("note.css");
await enc("index.bin", te(JSON.stringify({ ...stu, next: rd("next.html"), css, entries })));

const v = Date.now().toString(36);
const tpl = fs.readFileSync(path.join(ROOT, "tools", "review_archive.tpl.html"), "utf8");
const html = tpl
  .replaceAll("{{SALT}}", cfg.salt)
  .replaceAll("{{ITER}}", String(cfg.iterations))
  .replaceAll("{{LSALT}}", cfg.linkSalt)
  .replaceAll("{{MSALT}}", master.salt)
  .replaceAll("{{MITER}}", String(master.iterations))
  .replaceAll("{{TOKEN}}", cfg.token)
  .replaceAll("{{V}}", v)
  .replaceAll("{{URL}}", `https://yukitchy.github.io/booking-trends-board/notes/${cfg.token}/`);
fs.writeFileSync(path.join(OUT, "index.html"), html);
const og = path.join(ROOT, "tools", "review_archive_og.jpg");
if (fs.existsSync(og)) fs.copyFileSync(og, path.join(OUT, "og-notebook4-20261215.jpg"));
console.log(`built ${OUT} entries=${entries.length} files=${fs.readdirSync(D).length}`);
