/* 日本語復習ノートの描画（生徒ページと、Sensei Deskの復習ノートタブで共通）。
   データは呼び出し側が渡す。このファイル自体には誰のノートも入っていない。 */
(function(){
const CSS=`
.rn-root{--rn-navy:#14265e;--rn-deep:#0b2a7a;--rn-blue:#2563eb;--rn-yellow:#ffe45c;--rn-line:#dbe6ff;--rn-mut:#5b6b93;--rn-bg:#fffdf4;color:var(--rn-navy);min-width:0}
body.rn-student{margin:0;background:#fffdf4;font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;color:#14265e;line-height:1.65;-webkit-text-size-adjust:100%}
body.rn-student *{box-sizing:border-box}
.rn-page{max-width:720px;margin:0 auto;padding:28px 18px 60px}
.rn-head{margin-bottom:18px}
.rn-brand{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:800;color:#5b6b93}
.rn-mark{display:inline-block;width:22px;height:22px;border-radius:7px;background:#2563eb;position:relative}
.rn-mark::after{content:"";position:absolute;left:6px;right:6px;top:7px;height:8px;border-top:2.5px solid #ffe45c;border-bottom:2.5px solid #ffe45c}
.rn-head h1{font-size:30px;line-height:1.25;margin:6px 0 6px;color:#0b2a7a;font-weight:900}
.rn-lead{font-size:14px;color:#5b6b93;margin:0}
.rn-foot{margin-top:26px;font-size:12px;color:#5b6b93;text-align:center;line-height:1.7}
.rn-card{background:#fff;border:2px solid var(--rn-line);border-radius:20px;margin:0 0 14px;box-shadow:0 5px 0 #eaf0ff;overflow:hidden;min-width:0}
.rn-card>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:12px;padding:14px 16px;min-width:0}
.rn-card>summary::-webkit-details-marker{display:none}
.rn-date{flex:0 0 auto;display:flex;flex-direction:column;align-items:center;justify-content:center;width:54px;height:54px;border-radius:14px;background:var(--rn-yellow);color:var(--rn-deep);font-weight:900;line-height:1.05}
.rn-date b{font:900 20px/1 ui-monospace,SFMono-Regular,Menlo,monospace;font-variant-numeric:tabular-nums}
.rn-date small{font-size:10.5px;margin-top:3px}
.rn-ttl{flex:1 1 auto;min-width:0}
.rn-ttl b{display:block;font-size:17px;font-weight:900;color:var(--rn-deep);line-height:1.35;overflow-wrap:anywhere}
.rn-ttl span{display:block;font-size:13px;color:var(--rn-mut);font-weight:700}
.rn-new{flex:0 0 auto;font-size:11px;font-weight:900;background:var(--rn-blue);color:#fff;border-radius:999px;padding:2px 9px}
.rn-chev{flex:0 0 auto;width:26px;height:26px;border-radius:50%;background:#eef3ff;color:var(--rn-blue);display:flex;align-items:center;justify-content:center;font-weight:900;transition:transform .2s}
.rn-card[open] .rn-chev{transform:rotate(180deg)}
.rn-body{padding:2px 16px 16px;display:grid;gap:14px;min-width:0}
.rn-sec h4{display:flex;align-items:baseline;gap:8px;font-size:14px;font-weight:900;color:var(--rn-deep);margin:0 0 7px}
.rn-sec h4 small{font-size:11.5px;color:var(--rn-mut);font-weight:800}
.rn-sec h4::before{content:"";flex:0 0 auto;width:10px;height:10px;border-radius:3px;background:var(--rn-yellow);box-shadow:inset 0 0 0 1.5px #d9a400;transform:translateY(-1px)}
.rn-ph{display:grid;gap:7px}
.rn-ph div{background:#f8faff;border-radius:12px;padding:9px 12px;min-width:0}
.rn-ph b{display:block;font-size:16.5px;color:var(--rn-navy);overflow-wrap:anywhere}
.rn-ph i{display:block;font-style:normal;font-size:12.5px;color:var(--rn-mut);overflow-wrap:anywhere}
.rn-ph span{display:block;font-size:13.5px;font-weight:700;overflow-wrap:anywhere}
.rn-gr{background:#fff8d6;border:2px solid #f2d24b;border-radius:14px;padding:11px 13px}
.rn-gr b{display:block;font-size:16px;color:var(--rn-deep)}
.rn-gr p{margin:4px 0 6px;font-size:13.5px}
.rn-gr ul{margin:0;padding-left:1.1em;font-size:15px}
.rn-fx{display:grid;gap:7px}
.rn-fx div{display:flex;flex-wrap:wrap;column-gap:10px;row-gap:2px;align-items:baseline;font-size:15.5px;background:#f8faff;border-radius:12px;padding:9px 12px;min-width:0}
.rn-fx s{color:#b91c1c;text-decoration-thickness:2px;overflow-wrap:anywhere}
.rn-fx em{font-style:normal;color:var(--rn-mut);font-weight:900}
.rn-fx strong{color:#166534;overflow-wrap:anywhere}
.rn-fx p{flex:0 0 100%;margin:2px 0 0;font-size:12.5px;color:var(--rn-mut)}
.rn-hw{background:#eef3ff;border-radius:12px;padding:10px 12px;font-size:14.5px;font-weight:700}
.rn-qz{display:grid;gap:7px}
.rn-qz details{border:2px solid var(--rn-line);border-radius:12px;padding:8px 12px}
.rn-qz summary{cursor:pointer;font-size:14.5px;font-weight:800}
.rn-qz summary::after{content:"  Tap to see answer";font-size:11.5px;color:var(--rn-blue);font-weight:800}
.rn-qz details[open] summary::after{content:""}
.rn-qz p{margin:6px 0 0;font-size:15.5px;font-weight:900;color:#166534}
.rn-cm{display:flex;gap:10px;align-items:flex-start;font-size:14px}
.rn-cm span{flex:0 0 auto;width:30px;height:30px;border-radius:50%;background:var(--rn-navy);color:#fff;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:900}
.rn-cm p{margin:0;background:#fff;border:2px solid var(--rn-line);border-radius:4px 14px 14px 14px;padding:8px 12px;min-width:0}
.rn-empty{background:#fff;border:2px dashed var(--rn-line);border-radius:18px;padding:22px;text-align:center;color:var(--rn-mut);font-weight:700}
@media(max-width:520px){.rn-head h1{font-size:26px}}
`;
const st=document.createElement("style");st.textContent=CSS;document.head.appendChild(st);
const e=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const MON=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
function card(n,i){
  const d=new Date(n.date+"T00:00:00");
  const g=n.grammar||{};
  return `<details class="rn-card"${i===0?" open":""}>
<summary><span class="rn-date"><b>${d.getDate()}</b><small>${MON[d.getMonth()]} ${d.getFullYear()}</small></span>
<span class="rn-ttl"><b lang="ja">${e(n.title)}</b><span>${e(n.title_en)}</span></span>${i===0?'<span class="rn-new">NEW</span>':""}<span class="rn-chev" aria-hidden="true">⌄</span></summary>
<div class="rn-body">
${(n.phrases||[]).length?`<section class="rn-sec"><h4>Today's phrases <small lang="ja">きょうの表現</small></h4><div class="rn-ph">${n.phrases.map(p=>`<div><b lang="ja">${e(p.jp)}</b>${p.kana&&p.kana!==p.jp?`<i lang="ja">${e(p.kana)}</i>`:""}<span>${e(p.en)}</span></div>`).join("")}</div></section>`:""}
${g.point?`<section class="rn-sec"><h4>Grammar point <small lang="ja">文法</small></h4><div class="rn-gr"><b lang="ja">${e(g.point)}</b><p>${e(g.en)}</p>${(g.ex||[]).length?`<ul lang="ja">${g.ex.map(x=>`<li>${e(x)}</li>`).join("")}</ul>`:""}</div></section>`:""}
${(n.fixes||[]).length?`<section class="rn-sec"><h4>Your corrections <small lang="ja">直したところ</small></h4><div class="rn-fx">${n.fixes.map(f=>`<div><s lang="ja">${e(f.wrong)}</s><em>→</em><strong lang="ja">${e(f.right)}</strong><p>${e(f.why)}</p></div>`).join("")}</div></section>`:""}
${n.homework?`<section class="rn-sec"><h4>Homework <small lang="ja">しゅくだい</small></h4><div class="rn-hw">${e(n.homework)}</div></section>`:""}
${(n.quiz||[]).length?`<section class="rn-sec"><h4>Quick check <small lang="ja">ミニテスト</small></h4><div class="rn-qz">${n.quiz.map(q=>`<details><summary>${e(q.q)}</summary><p lang="ja">${e(q.a)}</p></details>`).join("")}</div></section>`:""}
${n.comment?`<section class="rn-sec rn-cm"><span aria-hidden="true">先</span><p>${e(n.comment)}</p></section>`:""}
</div></details>`;
}
window.RN={
  mount(el,notes){
    el.classList.add("rn-root");
    el.innerHTML=(notes&&notes.length)?notes.map(card).join(""):`<div class="rn-empty">No notes yet. Your first note appears after your next lesson.</div>`;
  }
};
})();
