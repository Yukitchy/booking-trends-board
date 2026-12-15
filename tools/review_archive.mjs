#!/usr/bin/env node
// 生徒の復習アーカイブ（案1 続きノート帳）— 合言葉つき暗号化ページを作る。
//
//   node tools/review_archive.mjs <非公開の生徒フォルダ>
//
// 非公開の生徒フォルダ（リポジトリの外。例 ~/workspace/lesson-memo-db/review-archive/robert-walker/）
//   config.json   {token, salt(base64), passphrase, iterations}   ← 合言葉はここだけ。リポジトリに入れない
//   student.json  {name, title, title_en, start}
//   next.html     「次のレッスンで聞きたいこと」ブロック（毎回差し替え）
//   note.css      ノートの見た目
//   lessons/<YYYY-MM-DD>/meta.json, body.html, audio/<n>.mp3
//
// 出力：notes/<token>/index.html（合言葉の入力画面＋表示プログラム。生徒名なし）
//       notes/<token>/d/*.bin       （AES-GCM で暗号化した中身。読める文は残らない）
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

const salt = Buffer.from(cfg.salt, "base64");
const base = await wc.subtle.importKey("raw", new TextEncoder().encode(cfg.passphrase), "PBKDF2", false, ["deriveKey"]);
const key = await wc.subtle.deriveKey(
  { name: "PBKDF2", salt, iterations: cfg.iterations, hash: "SHA-256" },
  base, { name: "AES-GCM", length: 256 }, false, ["encrypt"]);
async function enc(file, bytes) {
  const iv = wc.getRandomValues(new Uint8Array(12));
  const ct = new Uint8Array(await wc.subtle.encrypt({ name: "AES-GCM", iv }, key, bytes));
  const out = new Uint8Array(12 + ct.length);
  out.set(iv); out.set(ct, 12);
  fs.writeFileSync(path.join(D, file), out);
}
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
  await enc(`${id}.bin`, te(JSON.stringify({ body: rd(path.join(dir, "body.html")), audio })));
  entries.push(meta);
}
const css = rd("note.css");
await enc("index.bin", te(JSON.stringify({ ...stu, next: rd("next.html"), css, entries })));

const v = Date.now().toString(36);
const tpl = fs.readFileSync(path.join(ROOT, "tools", "review_archive.tpl.html"), "utf8");
const html = tpl
  .replaceAll("{{SALT}}", cfg.salt)
  .replaceAll("{{ITER}}", String(cfg.iterations))
  .replaceAll("{{TOKEN}}", cfg.token)
  .replaceAll("{{V}}", v)
  .replaceAll("{{URL}}", `https://yukitchy.github.io/booking-trends-board/notes/${cfg.token}/`);
fs.writeFileSync(path.join(OUT, "index.html"), html);
const og = path.join(ROOT, "tools", "review_archive_og.jpg");
if (fs.existsSync(og)) fs.copyFileSync(og, path.join(OUT, "og-notebook4-20261215.jpg"));
console.log(`built ${OUT} entries=${entries.length} files=${fs.readdirSync(D).length}`);
