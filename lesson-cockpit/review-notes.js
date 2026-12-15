/* Sensei Desk「復習ノート」タブ（先生側）。
   生徒一覧 → 各生徒のアーカイブ。右上の「生徒用リンクを発行」で、その生徒だけが見られるページのリンクを出す。
   ノートの正本は tools/review_notes_src.json、生成は tools/review_notes.py（レッスンごとに add → build）。
   index.html の本体には手を入れず、ここでタブ・画面・CSSを差し込む。 */
(function(){
const DATA=window.REVIEW_NOTES||{};
const ARCH=window.REVIEW_ARCHIVE||{}; /* 復習ノート本体の対応表（mini実名版だけ。公開版は空） */
/* mini（実名版）では server.py の API で発行・確認OKを本当に行う。公開の見本では従来どおり */
const MINI=!!window.JUGYO_MINI;
async function api(path,body){
  const r=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json","X-Jugyo":"1"},body:JSON.stringify(body)});
  const j=await r.json().catch(()=>({ok:false,error:"HTTP "+r.status}));
  if(!j.ok)throw new Error(j.error||("HTTP "+r.status));
  return j;
}
const drafts=n=>(DATA[n]?DATA[n].notes:[]).filter(x=>x.status==="draft").length;
const ISSUED="jl_review_issued";
const css=`
.rv-tools{display:flex;gap:10px;align-items:center;margin-bottom:14px}
.rv-tools .searchbox{flex:1 1 auto;margin:0}
.rv-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.rv-stu{display:flex;flex-direction:column;gap:8px;text-align:left;background:#fff;border:2px solid var(--line);border-radius:20px;padding:14px 16px;box-shadow:0 5px 0 #eaf0ff;color:inherit;font:inherit;min-width:0}
.rv-stu:hover{border-color:var(--blue)}
.rv-top{display:flex;align-items:center;gap:9px;min-width:0}
.rv-top b{font-size:17px;font-weight:900;color:var(--deep)}
.rv-top .rv-n{margin-left:auto;font:900 13px ui-monospace,SFMono-Regular,monospace;color:var(--deep);background:#fff8d6;border:1.5px solid #f2d24b;border-radius:999px;padding:1px 9px;font-variant-numeric:tabular-nums}
.rv-goal{font-size:12.5px;color:var(--mut);font-weight:700}
.rv-last{font-size:13.5px;font-weight:800;background:#f8faff;border-radius:12px;padding:7px 10px;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rv-last small{color:var(--mut);font-weight:800;margin-right:6px}
.rv-tags{display:flex;flex-wrap:wrap;gap:6px}
.rv-tag{font-size:11.5px;font-weight:900;border-radius:999px;padding:1px 9px;background:#eef3ff;color:var(--deep)}
.rv-tag.ok{background:#dcfce7;color:#166534}
.rv-tag.wait{background:#fff8d6;color:#713f12}
.rv-tag.end{background:#f1f5f9;color:#475569}
.rv-h{font-size:13px;font-weight:900;color:var(--mut);margin:20px 2px 8px}
.rv-bar{display:flex;align-items:center;gap:10px;margin-bottom:12px;min-width:0}
.rv-back{flex:0 0 auto;border:2px solid var(--line);background:#fff;color:var(--blue);border-radius:999px;padding:7px 14px;font-weight:900;font-size:13.5px}
.rv-issue{margin-left:auto;flex:0 0 auto;display:inline-flex;align-items:center;gap:7px;background:var(--blue);color:#fff;border:0;border-radius:999px;padding:10px 16px;font-weight:900;font-size:14px;box-shadow:0 4px 0 var(--navy)}
.rv-issue:active{transform:translateY(2px);box-shadow:0 2px 0 var(--navy)}
.rv-issue svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.rv-issue.done{background:#fff;color:var(--blue);border:2px solid var(--blue);box-shadow:none}
.rv-who{display:flex;align-items:center;gap:12px;background:#fff;border:2px solid var(--line);border-radius:20px;padding:14px 16px;margin-bottom:12px;min-width:0}
.rv-who b{display:block;font-size:22px;font-weight:900;color:var(--deep);line-height:1.25}
.rv-who span{display:block;font-size:13px;color:var(--mut);font-weight:700}
.rv-who .rv-cnt{margin-left:auto;text-align:right;flex:0 0 auto}
.rv-who .rv-cnt b{font:900 26px/1 ui-monospace,SFMono-Regular,monospace;font-variant-numeric:tabular-nums}
.rv-next{font-size:13px;font-weight:800;color:var(--deep);background:#eef3ff;border-radius:12px;padding:8px 12px;margin-bottom:14px}
.rv-next.wait{background:#fff8d6;color:#713f12}
.rv-link{display:flex;gap:8px;margin:12px 0 8px}
.rv-link input{flex:1 1 auto;min-width:0;border:2px solid var(--line);border-radius:12px;padding:10px 12px;font:600 13px ui-monospace,SFMono-Regular,monospace;color:var(--navy);background:#fff}
.rv-safe{display:grid;gap:6px;margin-top:12px;font-size:13px;font-weight:700}
.rv-safe div{display:flex;gap:8px;align-items:flex-start}
.rv-safe div::before{content:"✓";flex:0 0 auto;color:#166534;font-weight:900}
.dot.rv{width:14px;height:14px;flex-basis:14px}
.rv-s{display:none}
@media(max-width:820px){.rv-l{display:none}.rv-s{display:inline}.rv-issue{padding:10px 14px}.rv-who b{font-size:19px}}
.rv-tb{display:grid;gap:8px;background:#fff8d6;border:2px solid #f2d24b;border-radius:14px;padding:10px 12px;margin:2px 0 4px;font-size:13.5px}
.rv-tb.ok{background:#f0fdf4;border-color:#86efac}
.rv-tb b{font-weight:900;color:#713f12}.rv-tb.ok b{color:#166534}
.rv-tb ul{margin:0;padding-left:1.2em;font-weight:700;color:#5b4a12}
.rv-tb .rv-acts{display:flex;gap:8px;flex-wrap:wrap}
.rv-tb button{border:0;border-radius:999px;padding:8px 14px;font-weight:900;font-size:13.5px;background:var(--blue);color:#fff;box-shadow:0 3px 0 var(--navy)}
.rv-tb button.sub{background:#fff;color:var(--blue);border:2px solid var(--blue);box-shadow:none}
.rv-tb button:disabled{opacity:.55}
.rv-tag.draft{background:#fff8d6;color:#713f12}
.tabbar{grid-template-columns:repeat(7,minmax(0,1fr))!important}
`;
const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);

/* --- タブとナビを差し込む --- */
const ICO=`<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M4.2 5.2c2.6-.9 5.2-.6 7.8 1v13.6c-2.6-1.6-5.2-1.9-7.8-1Z"/><path class="a" d="M19.8 5.2c-2.6-.9-5.2-.6-7.8 1v13.6c2.6-1.6 5.2-1.9 7.8-1Z"/><path d="M14.6 9.6h2.8M14.6 12.6h2.8"/></svg>`;
const side=document.querySelector('aside .navbtn[data-tab="students"]');
if(side){const b=document.createElement("button");b.className="navbtn";b.dataset.tab="review";b.innerHTML=ICO+" 復習ノート";side.after(b)}
const tb=document.querySelector('.tabbar .tab[data-tab="students"]');
if(tb){const b=document.createElement("button");b.className="tab";b.dataset.tab="review";b.setAttribute("aria-label","復習ノート");b.title="復習ノート";b.innerHTML=ICO;tb.after(b)}
const sec=document.createElement("section");sec.className="screen";sec.id="screen-review";
const anchorSec=document.getElementById("screen-students");
(anchorSec?anchorSec.after(sec):document.querySelector("main .col").appendChild(sec));
if(typeof TABS!=="undefined"&&!TABS.includes("review"))TABS.push("review");
document.querySelectorAll('[data-tab="review"]').forEach(b=>b.addEventListener("click",()=>{cur=null;switchTab("review");render()}));

/* --- 状態 --- */
let cur=null,q="";
const issued=()=>{
  if(MINI){const m={};Object.entries(DATA).forEach(([k,v])=>{if(v.issued)m[k]=v.issued});return m}
  try{return JSON.parse(localStorage.getItem(ISSUED)||"{}")}catch(_){return{}}};
const stuOf=name=>(typeof STUDENTS!=="undefined"?STUDENTS:[]).find(s=>s.name===name)||{name,color:"#2563eb",goal:"",level:""};
const mdj=s=>(+s.slice(5,7))+"/"+(+s.slice(8,10));
const names=()=>{
  const all=(typeof STUDENTS!=="undefined"?STUDENTS.map(s=>s.name):[]);
  Object.keys(DATA).forEach(n=>{if(!all.includes(n))all.push(n)});
  Object.keys(ARCH).forEach(n=>{if(!all.includes(n))all.push(n)});
  return all;
};
/* 直近のレッスンがあるのにノートが無い＝作成待ち */
function waiting(name){
  const s=stuOf(name),d=DATA[name],latest=d&&d.notes[0]?d.notes[0].date:"";
  const since=MINI&&window.JUGYO_REAL&&window.JUGYO_REAL.notesSince||"";  /* mini：Geminiメモが始まる前のレッスンは待ちにしない */
  return s.lastE&&!s.until&&s.lastE.date>latest&&s.lastE.date>=since?s.lastE.date:null;
}

/* 並び順：直近レッスン／ノート更新の新しい順。どちらも無い生徒は後ろ */
function recentKey(name){
  const s=stuOf(name),d=DATA[name],ar=ARCH[name];
  const cand=[];
  if(s.lastE&&s.lastE.date)cand.push(s.lastE.date+String(s.lastE.start||0).padStart(4,"0"));
  if(d)d.notes.forEach(x=>{if(x.date)cand.push(x.date+"9999")});
  if(ar&&ar.latest)cand.push(ar.latest+"9999");
  return cand.sort().pop()||"";
}
const byRecent=(a,b)=>{
  const ka=recentKey(a),kb=recentKey(b);
  if(ka!==kb)return ka>kb?-1:1;
  return a.localeCompare(b,"ja");
};

function render(){
  if(cur)return renderArchive(cur);
  const all=names().filter(n=>{
    if(!q)return true;const s=stuOf(n),d=DATA[n];
    return (n+s.goal+(s.works||[]).join("")+(d?d.notes.map(x=>x.title+x.title_en).join(""):"")).toLowerCase().includes(q.toLowerCase());
  });
  const active=all.filter(n=>!stuOf(n).until).sort(byRecent),ended=all.filter(n=>stuOf(n).until).sort(byRecent);
  const total=Object.values(DATA).reduce((a,d)=>a+d.notes.length,0);
  const wait=names().filter(waiting).length;
  sec.innerHTML=`
<div class="alert"><b>復習ノート</b>${MINI?"（mini・実名）":""}：レッスンのたびに生徒ごとに1枚ずつ増える日本語の復習ノート。全${total}枚${wait?`・<b>作成待ち ${wait}人</b>`:""}。生徒を選ぶとアーカイブ、右上から生徒専用リンクを発行。${MINI?"Geminiメモから作った下書きは、確認OKにした分だけ生徒のページに載る。":""}</div>
<div class="rv-tools"><div class="searchbox"><input id="rvQ" type="search" placeholder="生徒・テーマで探す（例：て形、敬語）" aria-label="復習ノートを探す" value="${esc(q)}"></div></div>
<div class="rv-grid">${active.map(cardHtml).join("")||'<p class="sub">見つかりませんでした</p>'}</div>
${ended.length?`<h3 class="rv-h">レッスン終了（アーカイブだけ残す）</h3><div class="rv-grid">${ended.map(cardHtml).join("")}</div>`:""}`;
  const inp=sec.querySelector("#rvQ");
  inp.addEventListener("input",()=>{q=inp.value;const p=inp.selectionStart;render();const n=sec.querySelector("#rvQ");n.focus();n.setSelectionRange(p,p)});
  sec.querySelectorAll("[data-rv]").forEach(b=>b.addEventListener("click",()=>{cur=b.dataset.rv;render();window.scrollTo({top:0})}));
}
function cardHtml(n){
  const s=stuOf(n),d=DATA[n],notes=d?d.notes:[],w=waiting(n),iss=issued()[n],ar=ARCH[n];
  return `<button type="button" class="rv-stu" data-rv="${esc(n)}">
<span class="rv-top"><i class="dot rv" style="background:${s.color}"></i><b>${esc(n)}</b><span class="rv-n">${notes.length+(ar?ar.lessons:0)}枚</span></span>
<span class="rv-goal">${esc([s.level,s.goal].filter(Boolean).join("・"))}</span>
<span class="rv-last">${ar&&ar.latest?`<small>${mdj(ar.latest)}</small>${esc(ar.latest_title||"復習ノート本体")}`:notes[0]?`<small>${mdj(notes[0].date)}</small>${esc(notes[0].title)}`:'<small>まだノートなし</small>'}</span>
<span class="rv-tags">${s.until?'<span class="rv-tag end">終了</span>':w?`<span class="rv-tag wait">${mdj(w)} 作成待ち</span>`:notes.length?'<span class="rv-tag ok">最新まで作成済み</span>':""}${MINI&&drafts(n)?`<span class="rv-tag draft">確認待ち ${drafts(n)}枚</span>`:""}${ar?'<span class="rv-tag ok">ノート本体をここで読める</span>':""}${iss?'<span class="rv-tag">リンク発行済み</span>':""}</span>
</button>`;
}

function renderArchive(n){
  const s=stuOf(n),d=DATA[n],notes=d?d.notes:[],w=waiting(n),iss=issued()[n],ar=ARCH[n];
  const next=s.until?`レッスンは ${mdj(s.until)} で終了。アーカイブは生徒のリンクから見られるまま残す。`
    :w?`${mdj(w)} のレッスンのノートがまだ。Geminiメモが届いたら1枚足す。`
    :s.nextE?`次回 ${s.next} のレッスンのあと、ここに1枚追加される。`:"次のレッスンのあと、ここに1枚追加される。";
  sec.innerHTML=`
<div class="rv-bar"><button type="button" class="rv-back" id="rvBack">‹ 生徒一覧</button>
<button type="button" class="rv-issue${iss?" done":""}" id="rvIssue" ${d?"":"disabled"}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4.5 4.5 0 0 0 6.4 0l3.2-3.2a4.5 4.5 0 0 0-6.4-6.4L12 5.6"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3.2 3.2a4.5 4.5 0 0 0 6.4 6.4l1.2-1.2"/></svg><span class="rv-l">${iss?"生徒用リンク（発行済み）":"生徒用リンクを発行"}</span><span class="rv-s">${iss?"発行済み":"リンク発行"}</span></button></div>
<div class="rv-who"><i class="dot rv" style="background:${s.color}"></i><div><b>${esc(n)}</b><span>${esc([s.level,s.goal].filter(Boolean).join("・"))}${notes.length?` ／ ${mdj(notes[notes.length-1].date)}〜`:""}</span></div><div class="rv-cnt"><b>${notes.length+(ar?ar.lessons:0)}</b><span>枚</span></div></div>
<div class="rv-next${w?" wait":""}">${esc(next)}</div>
<div id="rvArchive"></div><div id="rvNotes"></div>`;
  if(window.RA)RA.mount(sec.querySelector("#rvArchive"),n);
  RN.mount(sec.querySelector("#rvNotes"),notes);
  if(MINI)decorate(n,notes);
  sec.querySelector("#rvBack").addEventListener("click",()=>{cur=null;render();window.scrollTo({top:0})});
  sec.querySelector("#rvIssue").addEventListener("click",()=>openIssue(n));
}

async function openIssue(n){
  const d=DATA[n];if(!d)return;
  if(MINI)return openIssueMini(n);
  const m=issued();if(!m[n]){m[n]=new Date().toISOString().slice(0,10);localStorage.setItem(ISSUED,JSON.stringify(m))}
  openPanel(`<h3 style="font-size:19px;font-weight:900;color:var(--deep);margin-bottom:4px">${esc(n)} 専用リンク</h3>
<p class="sub" style="color:var(--mut);font-size:13.5px">このリンクを ${esc(n)} だけに送る（発行 ${mdj(m[n])}）。</p>
<div class="rv-link"><input id="rvUrl" readonly value="${esc(d.url)}" aria-label="生徒用リンク"><button class="btn" type="button" id="rvCopy">コピー</button></div>
<div class="btnrow"><a class="btn ghost" href="${esc(d.url)}" target="_blank" rel="noopener" style="text-decoration:none">生徒の見え方を開く ↗</a></div>
<div class="rv-safe">
<div>開いて見えるのは ${esc(n)} のノート ${d.notes.length}枚だけ</div>
<div>他の生徒の名前・ノート・リンクはページに一切入っていない</div>
<div>推測できない長い合言葉つきのURL・検索エンジンには出さない設定</div>
<div>レッスンのたびに同じリンクのまま中身が増える（送り直し不要）</div>
</div>
<p class="sub" style="margin-top:14px;font-size:12.5px;color:var(--mut)">リンクを他の人に知られたら作り直す：<code>python3 tools/review_notes.py rotate ${esc(n)}</code>（古いリンクは開けなくなる）</p>`);
  const inp=document.getElementById("rvUrl");
  document.getElementById("rvCopy").addEventListener("click",async()=>{
    try{await navigator.clipboard.writeText(d.url)}catch(_){inp.select();document.execCommand&&document.execCommand("copy")}
    toast(n+" のリンクをコピーした");
  });
  if(cur===n)renderArchive(n);
}

/* ---- mini：下書きの確認OK・本当の発行 ---- */
function decorate(n,notes){
  sec.querySelectorAll("#rvNotes .rn-card").forEach((c,i)=>{
    const x=notes[i];if(!x)return;const ok=x.status==="ok";
    const box=document.createElement("div");box.className="rv-tb"+(ok?" ok":"");
    box.innerHTML=ok?`<b>確認OK${DATA[n].url?"・生徒のページに載っている":"（リンクを発行すると生徒が見られる）"}</b><div class="rv-acts"><button type="button" class="sub" data-a="0">下書きに戻す</button></div>`
      :`<b>下書き（生徒にはまだ見えない）</b>${(x.check||[]).length?`<ul>${x.check.map(c=>`<li>${esc(c)}</li>`).join("")}</ul>`:""}<div class="rv-acts"><button type="button" data-a="1">確認OK・生徒のページに載せる</button></div>`;
    box.querySelector("button").addEventListener("click",async ev=>{
      const b=ev.currentTarget;b.disabled=true;b.textContent="反映中…";
      try{const j=await api("/api/approve",{name:n,date:x.date,ok:b.dataset.a==="1"});DATA[n]=j.student;
        toast(b.dataset.a==="1"?(DATA[n].url?"生徒のページに載せた（1〜2分で反映）":"確認OK。リンクを発行すると生徒が見られる"):"下書きに戻した（生徒のページから外した）");renderArchive(n)}
      catch(e){toast("失敗："+e.message);b.disabled=false;b.textContent="もう一度"}
    });
    c.querySelector(".rn-body").prepend(box);
  });
}
async function openIssueMini(n){
  let d=DATA[n];
  if(!d.url){
    const okN=d.notes.filter(x=>x.status==="ok").length;
    if(!confirm(`${n} 専用のリンクを発行する？\n載るのは確認OKのノート ${okN}枚だけ（下書き ${d.notes.length-okN}枚は載らない）。`))return;
    const b=sec.querySelector("#rvIssue");if(b){b.disabled=true;b.querySelector(".rv-l").textContent="発行中…"}
    try{const j=await api("/api/issue",{name:n});DATA[n]=d=j.student}
    catch(e){toast("発行できなかった："+e.message);if(cur===n)renderArchive(n);return}
  }
  const okN=d.notes.filter(x=>x.status==="ok").length;
  openPanel(`<h3 style="font-size:19px;font-weight:900;color:var(--deep);margin-bottom:4px">${esc(n)} 専用リンク</h3>
<p class="sub" style="color:var(--mut);font-size:13.5px">このリンクを ${esc(n)} だけに送る（発行 ${mdj(d.issued)}）。初回は1〜2分後から開ける。</p>
<div class="rv-link"><input id="rvUrl" readonly value="${esc(d.url)}" aria-label="生徒用リンク"><button class="btn" type="button" id="rvCopy">コピー</button></div>
<div class="btnrow"><a class="btn ghost" href="${esc(d.url)}" target="_blank" rel="noopener" style="text-decoration:none">生徒の見え方を開く ↗</a></div>
<div class="rv-safe">
<div>開いて見えるのは ${esc(n)} の確認OKのノート ${okN}枚だけ（下書きは載らない）</div>
<div>ページの中身は暗号化してあり、鍵はリンクの「#k=」以降にだけ入っている（GitHubにも鍵は無い）</div>
<div>他の生徒の名前・ノート・リンクはページに一切入っていない・検索エンジンには出さない設定</div>
<div>確認OKを押すたびに同じリンクのまま中身が増える（送り直し不要）</div>
</div>
<div class="btnrow" style="margin-top:14px"><button class="btn ghost" type="button" id="rvRotate">リンクを作り直す（古いリンクは開けなくなる）</button></div>`);
  const inp=document.getElementById("rvUrl");
  document.getElementById("rvCopy").addEventListener("click",async()=>{
    try{await navigator.clipboard.writeText(d.url)}catch(_){inp.select();document.execCommand&&document.execCommand("copy")}
    toast(n+" のリンクをコピーした");
  });
  document.getElementById("rvRotate").addEventListener("click",async ev=>{
    if(!confirm(n+" のリンクを作り直す？ 今のリンクは開けなくなる。"))return;
    ev.currentTarget.disabled=true;
    try{const j=await api("/api/rotate",{name:n});DATA[n]=j.student;toast("新しいリンクにした");openIssueMini(n)}
    catch(e){toast("失敗："+e.message)}
  });
  if(cur===n)renderArchive(n);
}

render();
if((window.RV_HASH||location.hash)==="#review")switchTab("review");
})();
