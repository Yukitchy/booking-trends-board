// 俺の玉 再現テスト: 「回答 → 更新（古いカードで上書き・棚卸し再生成を含む）→ 回答が残る」
// 使い方: node repro_test.mjs <tama-cockpit/index.html のパス> <decisions.jsonl のパス>
// ネットワークは page.route で全部差し替える（受付サーバー・公開ログ・GitHub Pages を模擬）。
import { createRequire } from "module";
const require = createRequire("/home/hatch/workspace/tsuarogu-read-pc-nav/");
const { chromium } = require("playwright-core");
import fs from "fs";

const [, , HTML_PATH, LOG_PATH] = process.argv;
const ORIGIN = "https://yukitchy.github.io";
const PAGE = ORIGIN + "/booking-trends-board/tama-cockpit/";
const MINI = "https://yuukimac-mini.taila43dd0.ts.net:8896";
const exe = fs.readdirSync(process.env.HOME + "/.cache/ms-playwright").filter(d => d.startsWith("chromium_headless_shell"))
  .map(d => `${process.env.HOME}/.cache/ms-playwright/${d}/chrome-headless-shell-linux64/chrome-headless-shell`)[0];

const fresh = fs.readFileSync(HTML_PATH, "utf8");
// 「古いカード」版: 玉32 のカードから decision/ack を消し、lane を today に戻した状態（棚卸し・再生成が古い版で上書きした想定）
const stale = fresh.replace(/\n\{id:32,[^\n]*/, m => m.replace(/decision:"[^"]*",/, "").replace(/ack:"[^"]*",/, "").replace(/lane:"[^"]*"/, 'lane:"today"'));
let servedHtml = stale;               // GitHub Pages が配っている index.html
let repoLog = fs.readFileSync(LOG_PATH, "utf8").split("\n").filter(l => l && JSON.parse(l).tama !== 32).join("\n") + "\n"; // 公開ログ（玉32の回答がまだ載っていない時点）
const inbox = [];                     // mini 受付サーバーの inbox
let miniUp = true;
const results = [];
const ok = (name, cond, extra = "") => { results.push([cond ? "PASS" : "FAIL", name, extra]); };

const browser = await chromium.launch({ executablePath: exe });
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
await ctx.route("**/*", async route => {
  const u = new URL(route.request().url());
  const cors = { "Access-Control-Allow-Origin": ORIGIN, "Content-Type": "application/json" };
  if (u.origin === MINI) {
    if (!miniUp) return route.abort();
    if (route.request().method() === "OPTIONS") return route.fulfill({ status: 204, headers: { ...cors, "Access-Control-Allow-Methods": "GET,POST", "Access-Control-Allow-Headers": "Content-Type" } });
    if (u.pathname === "/decide") {
      const body = JSON.parse(route.request().postData());
      const at = new Date().toISOString().replace(/\.\d+Z$/, "Z");
      const id = "t" + inbox.length;
      inbox.push({ id, at, lines: body.lines });
      return route.fulfill({ status: 200, headers: cors, body: JSON.stringify({ ok: true, id, at }) });
    }
    if (u.pathname === "/decisions") {
      const ds = [];
      for (const r of inbox) for (const l of r.lines) { const m = /^玉(\d+)「([\s\S]*?)」→ ([\s\S]*)$/.exec(l); if (m) ds.push({ tama: +m[1], title: m[2], answer: m[3], kind: m[3].startsWith("取り消し") ? "reopen" : "answer", at: r.at, src: "inbox:" + r.id, by: "iphone" }); }
      return route.fulfill({ status: 200, headers: cors, body: JSON.stringify({ ok: true, decisions: ds }) });
    }
  }
  if (u.origin === ORIGIN && u.pathname === "/booking-trends-board/tama-cockpit/") return route.fulfill({ status: 200, contentType: "text/html", body: servedHtml });
  if (u.origin === ORIGIN && u.pathname.endsWith("/tama-cockpit/decisions.jsonl")) return route.fulfill({ status: 200, contentType: "application/json", body: repoLog });
  return route.fulfill({ status: 200, body: "" });
});
const page = await ctx.newPage();
const errors = [];
page.on("pageerror", e => errors.push(e.message));
const settle = () => page.waitForTimeout(900);
const cardText = id => page.evaluate(id => document.getElementById("card-" + id)?.innerText || "", id);
const laneOf = id => page.evaluate(id => effLane(ITEMS.find(i => i.id === id)), id);
const listMode = () => page.evaluate(() => { document.body.classList.add("mode-list"); filter = "running"; render(); });

// 1) 古いカード版を開く → 玉32 は判断待ちに戻っている（＝事故時の見え方）。そこで回答する
await page.goto(PAGE); await settle();
ok("古い版では玉32が判断待ちに見える（事故の再現条件）", (await laneOf(32)) === "today");
await page.evaluate(() => { decided[32] = "other:テスト回答：今回きりで今後ログイン不要の仕組みを"; saveDecided(); });
await page.evaluate(() => document.getElementById("startBtn").click()); await page.waitForTimeout(600);
ok("回答が受付に届いた", inbox.length === 1 && inbox[0].lines[0].includes("玉32"));
ok("送信直後は実行中へ", (await laneOf(32)) === "running");

// 2) 更新（まだ公開ログ・カードとも古いまま。miniは生きている）
await page.reload(); await settle();
ok("更新後も玉32は実行中のまま", (await laneOf(32)) === "running");
await listMode(); await settle();
ok("更新後もカードに回答が表示される", (await cardText(32)).includes("テスト回答"), (await cardText(32)).slice(0, 80));

// 3) mini に届かない状態（Tailscale切れ）で更新 → 端末の送信記録で回答が残る
miniUp = false; await page.reload(); await settle(); await listMode(); await settle();
ok("mini不達でも更新後に回答が残る（端末記録）", (await laneOf(32)) === "running" && (await cardText(32)).includes("テスト回答"));

// 4) 別の端末（localStorage 空）で開く → mini の /decisions から回答が出る
miniUp = true;
await page.evaluate(() => localStorage.clear());
await page.reload(); await settle(); await listMode(); await settle();
ok("端末記録なし（別端末）でもminiの決定一覧から回答が出る", (await laneOf(32)) === "running" && (await cardText(32)).includes("テスト回答"));

// 5) 受付サーバーが公開ログへ追記 → 端末記録は公開ログで確認できたら片付く。mini 不達・端末記録なしでも公開ログだけで回答が出る
const r = inbox[0];
repoLog += JSON.stringify({ tama: 32, title: "t", answer: /^玉\d+「[\s\S]*?」→ ([\s\S]*)$/.exec(r.lines[0])[1], kind: "answer", at: r.at, src: "inbox:" + r.id, by: "iphone" }) + "\n";
miniUp = false; await page.evaluate(() => localStorage.clear());
await page.reload(); await settle(); await listMode(); await settle();
ok("公開ログだけでも回答が出る（mini不達・別端末）", (await laneOf(32)) === "running" && (await cardText(32)).includes("テスト回答"));

// 6) 棚卸しがさらに古いカードで上書き（decision も ack も無い版）→ 回答は出続け、未反映として知らせる
servedHtml = stale; await page.reload(); await settle(); await listMode(); await settle();
const alert = await page.evaluate(() => document.querySelector(".dec-alert")?.innerText || "");
ok("古い版で上書きされても回答が表示される", (await cardText(32)).includes("テスト回答"));
ok("未反映の検知バナーが出る", alert.includes("玉32"), alert.replace(/\n/g, " ").slice(0, 120));

// 7) 競合: もっと新しい回答（チャット由来 record）→ 新しい方が勝つ
repoLog += JSON.stringify({ tama: 32, title: "t", answer: "チャットで後から：Viatorだけ先に", kind: "answer", at: new Date(Date.now() + 1000).toISOString().replace(/\.\d+Z$/, "Z"), src: "chat:x", by: "chat" }) + "\n";
await page.reload(); await settle(); await listMode(); await settle();
ok("新しい決定が勝つ", (await cardText(32)).includes("チャットで後から") && !(await cardText(32)).includes("テスト回答"));

// 8) カード本文に反映して ack を付けた版 → 未反映バナーが消える
const ackAt = repoLog.trim().split("\n").map(JSON.parse).filter(d => d.tama === 32).map(d => d.at).sort().pop();
servedHtml = stale.replace(/\n\{id:32,/, `\n{id:32,ack:"${ackAt}",decision:"Viatorだけ先に（反映済み）",`);
await page.reload(); await settle(); await listMode(); await settle();
const alert2 = await page.evaluate(() => document.querySelector(".dec-alert")?.innerText || "");
ok("ack後は玉32の未反映表示が消える", !alert2.includes("玉32"), alert2.slice(0, 80));

// 9) 本物の現行版（fresh）＋本物の公開ログ: 玉31・32 に回答が表示され、未反映なし
servedHtml = fresh; repoLog = fs.readFileSync(LOG_PATH, "utf8"); miniUp = false;
await page.evaluate(() => localStorage.clear()); await page.reload(); await settle(); await listMode(); await settle();
for (const id of [31, 32]) ok(`現行版: 玉${id}が実行中で回答が表示される`, (await laneOf(id)) === "running" && (await cardText(id)).includes("あなたの回答"), (await cardText(id)).split("あなたの回答")[1]?.slice(0, 60));
const alert3 = await page.evaluate(() => document.querySelector(".dec-alert")?.innerText || "");
ok("現行版: 玉31・32に未反映表示なし", !/玉3[12](?!\d)/.test(alert3), alert3.replace(/\n/g, " ").slice(0, 200));
await page.screenshot({ path: "/tmp/tama-repro-final.png", fullPage: false });

ok("ページのJSエラーなし", errors.length === 0, errors.join(" | "));
await browser.close();
for (const [s, n, e] of results) console.log(`${s}  ${n}${e ? "  — " + e : ""}`);
const fails = results.filter(r => r[0] === "FAIL").length;
console.log(fails ? `\n${fails} FAIL` : `\nALL PASS (${results.length})`);
process.exit(fails ? 1 : 0);
