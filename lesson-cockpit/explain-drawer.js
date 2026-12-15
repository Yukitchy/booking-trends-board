/* Sensei Desk「説明の引き出し」（出し直し5案の案3）。
   文法名を打つと、前に他の生徒で効いた説明と例文が「効いた順」に並ぶ。
   ・効いたかどうか：その生徒の次の5分テスト（まちがい5分テストの記録）で自動で印がつく。テストがない時は10秒メモの一言か、手で印をつける
   ・入口：専用画面（PCは左のナビ、スマホは教え方チップスの上の帯）／レッスン中のシート（板書に出す・板書から引き出しに入れる）／直前ブリーフの「効いた説明あり」
   ・公開の見本は板書と10秒メモから切り出した想定の仮名データ。足した説明・印・ブリーフ指定はこの端末の localStorage
   index.html の本体には差し込み口（ブリーフの1行・レッスンシートの1枠）だけを置き、画面とCSSはここで差し込む。 */
(function(){
if(typeof STUDENTS==="undefined")return;
const MINI=!!window.JUGYO_MINI;
const KEY="jugyo-explain";
const load=()=>{const d=loadJ(KEY,{});return {added:d.added||[],mark:d.mark||{},pin:d.pin||{},gone:d.gone||[]}};
const save=d=>localStorage.setItem(KEY,JSON.stringify(d));
const ago=n=>{const d=new Date(NOW);d.setDate(d.getDate()-n);return iso(d)};
const hl=t=>esc(t).replace(/\[(.+?)\]/g,"<em>$1</em>");
const plain=t=>String(t).replace(/\[(.+?)\]/g,"$1");
const short=(t,n)=>{t=plain(t);return t.length>n?t.slice(0,n)+"…":t};
const byName=n=>STUDENTS.find(s=>s.name===n)||null;

/* 文法の種類ごとの検索語（1〜2文字の語は、ここに書いた語とだけ当てる） */
const CAT_TAGS={
"助詞（は/が）":["は","が","助詞","主題","主語","wa","ga"],
"助詞（を/に）":["を","に","助詞","o","ni"],
"て形":["て形","て","って","んで","te"],
"敬語・丁寧さ":["敬語","尊敬","謙譲","丁寧","ていねい","keigo"],
"動詞の活用":["活用","ます形","たい","動詞","辞書形"],
"長音・促音":["長音","促音","っ","ー","のばす"],
"カタカナ読み":["カタカナ","ー","katakana"],
"ひらがな読み書き":["ひらがな","hiragana"],
"文法の使い分け":["にしては","わりに","次第","ものの","N2"],
"くだけた言い方":["くだけた","ちゃう","ちゃった","なきゃ","タメ口"],
"数え方":["数え方","助数詞","枚","本","匹"],
"語尾":["語尾","よ","ね"],
"文の組み立て":["組み立て","ので","と思います","報告"],
"語彙不足で言い換え":["言い換え","語彙"],
"専門語彙":["作画","伏線","演出","専門"],
"聞き取り速度":["聞き取り","台詞"],
"読解速度":["読解","しかし","つまり"]
};
const CATS=Object.keys(CAT_TAGS);
const NOISE=new Set(["と","and","vs","や","／","/"]);

/* 見本（板書・10秒メモから切り出した想定。仮名）。ev は切り出し時点の証拠：t=test は次の5分テスト ok/n、t=memo は10秒メモの一言 */
const SEED=MINI?(window.JUGYO_EXPLAIN||[]):[
{id:"s1",st:"Bさん",cat:"助詞（は/が）",text:"[は]はスポットライト、[が]は新しく出てきたもの。",ex:"ピカチュウ[が]出てきた。ピカチュウ[は]電気タイプ。",src:"板書",d:17,ev:{t:"test",ok:3,n:3}},
{id:"s2",st:"Fさん",cat:"助詞（は/が）",text:"質問の答えは[が]：誰[が]来た？→田中さん[が]来た。",ex:"誰[が]作った？→宮崎監督[が]作った。",src:"板書",d:13,ev:{t:"memo",txt:"わかった顔"}},
{id:"s3",st:"Jさん",cat:"助詞（は/が）",text:"主語と主題の違い（文法用語で説明）",ex:"",src:"板書",d:30,ev:{t:"test",ok:0,n:3}},
{id:"s4",st:"Eさん",cat:"て形",text:"て形は歌で覚える：う・つ・る→[って]、む・ぶ・ぬ→[んで]、く→[いて]、ぐ→[いで]、す→[して]。",ex:"待つ→待[って]、読む→読[んで]、書く→書[いて]",src:"板書",d:20,ev:{t:"test",ok:3,n:3}},
{id:"s5",st:"Aさん",cat:"て形",text:"行く だけは例外：行[って]（行いて ではない）。例外は1つだけと先に言う。",ex:"京都へ[行って]きました",src:"10秒メモ",d:9,ev:{t:"memo",txt:"例外を1つだけと言ったら止まらなくなった"}},
{id:"s6",st:"Kさん",cat:"敬語・丁寧さ",text:"尊敬は相手を持ち上げる、謙譲は自分が下がる。エレベーターの絵で上と下。",ex:"部長が[ご覧になる]／私が[拝見する]",src:"板書",d:6,ev:{t:"test",ok:2,n:3}},
{id:"s7",st:"Dさん",cat:"敬語・丁寧さ",text:"まず3つだけ：[伺います]・[拝見します]・[承知しました]。会議で一番使う順。",ex:"明日、御社に[伺います]",src:"板書",d:24,ev:{t:"test",ok:3,n:3}},
{id:"s8",st:"Fさん",cat:"動詞の活用",text:"ます形の「ます」を外すと「たい」がつく：行きます→行き[たい]。",ex:"食べます→食べ[たい]、見ます→見[たい]",src:"板書",d:11,ev:{t:"test",ok:3,n:3}},
{id:"s9",st:"Bさん",cat:"動詞の活用",text:"辞書形からの変化表を最初に全部見せた",ex:"",src:"板書",d:27,ev:{t:"test",ok:1,n:3}},
{id:"s10",st:"Aさん",cat:"助詞（を/に）",text:"[に]は着くところ、[を]は動かすもの。乗る・会うは「に」。",ex:"電車[に]乗る。友達[に]会う。切符[を]買う。",src:"板書",d:15,ev:{t:"test",ok:3,n:3}},
{id:"s11",st:"Jさん",cat:"長音・促音",text:"手をたたいて拍を数える：き・っ・て（3拍）／き・て（2拍）。",ex:"[きって]＝stamp、[きて]＝come",src:"10秒メモ",d:19,ev:{t:"memo",txt:"手拍子で一発で直った"}},
{id:"s12",st:"Eさん",cat:"カタカナ読み",text:"ー は前の音をのばす棒。読む時に指で横に引く。",ex:"コ[ー]ヒ[ー]、ケ[ー]キ",src:"板書",d:8,ev:{t:"test",ok:3,n:3}},
{id:"s13",st:"Lさん",cat:"文法の使い分け",text:"[にしては]＝思ったより上、[わりに]＝比べると。ニュースの見出しで比べた。",ex:"子ども[にしては]上手。値段の[わりに]おいしい。",src:"板書",d:12,ev:{t:"test",ok:2,n:3}},
{id:"s14",st:"Iさん",cat:"くだけた言い方",text:"「〜てしまう」は「〜[ちゃう]」。アニメの台詞で3回聞かせてからまねする。",ex:"食べ[ちゃった]、忘れ[ちゃった]",src:"10秒メモ",d:40,ev:{t:"memo",txt:"台詞まねで笑ってた"}},
{id:"s15",st:"Fさん",cat:"数え方",text:"平たいものは[枚]、細長いものは[本]、小さい動物は[匹]。机の上の物を数える。",ex:"紙1[枚]、ペン2[本]、猫3[匹]",src:"板書",d:22,ev:{t:"test",ok:3,n:3}}
].map(x=>({...x,date:ago(x.d),seed:true}));

function all(){const D=load();return SEED.concat(D.added).filter(x=>!D.gone.includes(x.id))}

/* 効いたかどうか。lv 2=効いた 1=判定待ち・まあまあ 0=効かなかった */
function verdict(x){
  const D=load(),m=D.mark[x.id];
  if(m==="good")return {lv:2,r:1,label:"手で「効いた」"};
  if(m==="bad")return {lv:0,r:0,label:"手で「いまいち」"};
  const s=byName(x.st);
  if(s&&BANK[x.cat]&&s.mistakes.includes(x.cat)){
    const rec=testRec(s.idx),ids=BANK[x.cat].map((_,i)=>x.cat+"#"+i).filter(id=>rec[id]);
    if(ids.length){const ok=ids.filter(id=>rec[id].last==="ok").length,r=ok/ids.length;
      return {lv:r>=.67?2:r>=.34?1:0,r,label:`次の5分テスト ${ok}/${ids.length}`,live:true}}
  }
  if(x.ev&&x.ev.t==="test"){const r=x.ev.ok/x.ev.n;return {lv:r>=.67?2:r>=.34?1:0,r,label:`次の5分テスト ${x.ev.ok}/${x.ev.n}`}}
  if(x.ev&&x.ev.t==="memo")return {lv:2,r:.8,label:`10秒メモ「${x.ev.txt}」`};
  return {lv:1,r:.5,label:"判定待ち（次の5分テストで印がつく）"};
}
const score=x=>{const v=verdict(x);return v.lv*100+v.r*10+(x.date>ago(30)?1:0)};

/* 検索：「は と が」「はが」「は/が」「敬語」「て形」など */
function tokens(q){
  let t=q.trim().toLowerCase().split(/[\s、,・／/]+/).filter(Boolean);
  if(t.length>1)t=t.filter(w=>!NOISE.has(w));
  return t.flatMap(w=>/^[はがをにでへ]{2,4}$/.test(w)&&!CATS.some(c=>CAT_TAGS[c].includes(w))?[...w]:[w]);
}
function hit(x,t){
  const tags=CAT_TAGS[x.cat]||[],hay=(x.cat+" "+plain(x.text)+" "+plain(x.ex)+" "+(x.g||"")).toLowerCase();
  return t.filter(w=>tags.some(g=>g.toLowerCase()===w)||(x.g||"").split(/\s+/).includes(w)||(w.length>=2&&hay.includes(w))).length;
}
function search(q){
  const t=tokens(q),L=all();
  if(!t.length)return L.sort((a,b)=>score(b)-score(a));
  return L.map(x=>({x,h:hit(x,t)})).filter(o=>o.h>0).sort((a,b)=>b.h-a.h||score(b.x)-score(a.x)).map(o=>o.x);
}
/* 一緒に出やすい：同じ生徒のメモに一緒に出ている間違いの種類（生徒カルテから数える） */
function related(cat){
  const n={};STUDENTS.forEach(s=>{if(s.mistakes.includes(cat))s.mistakes.forEach(m=>{if(m!==cat)n[m]=(n[m]||0)+1})});
  return Object.keys(n).sort((a,b)=>n[b]-n[a]).slice(0,4);
}
const catLabel=c=>c.replace("助詞（","").replace("）","").replace("・丁寧さ","");
/* 生徒に効きそうな説明：その生徒の間違いの種類で、ほかの生徒に効いたもの */
function bestFor(s,noPin){
  const D=load(),pin=!noPin&&D.pin[s.idx]&&all().find(x=>x.id===D.pin[s.idx]);
  if(pin)return {x:pin,cat:pin.cat,pinned:true};
  for(const c of s.mistakes){const c2=all().filter(x=>x.cat===c&&x.st!==s.name&&verdict(x).lv===2).sort((a,b)=>score(b)-score(a))[0];if(c2)return {x:c2,cat:c}}
  return null;
}

/* ===== CSS ===== */
const css=`
.xd-top{display:flex;gap:8px;align-items:center;margin-bottom:12px;min-width:0}
.xd-top .searchbox{flex:1 1 auto;margin:0}
.xd-sb{position:relative;flex:1 1 auto;min-width:0;display:flex}
.xd-sb svg{position:absolute;left:15px;top:50%;width:19px;height:19px;transform:translateY(-50%);color:var(--blue);pointer-events:none}
.xd-sb input{flex:1 1 auto;min-width:0;border:2px solid var(--blue);border-radius:999px;padding:11px 17px 11px 42px;font-size:16px;font-family:inherit;font-weight:800;color:var(--navy);background:#fff}
.xd-sb input:focus{outline:3px solid #b9cdf7}
.xd-top .btn{flex:0 0 auto;white-space:nowrap}
.xd-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px;align-items:center;min-width:0}
.xd-chips .lb{font-size:12px;font-weight:900;color:var(--mut);margin-right:2px}
.xd-chips button{background:#fff;border:2px solid var(--line);color:var(--navy);border-radius:999px;padding:5px 12px;font-weight:800;font-size:13px;line-height:1.3}
.xd-chips button.on{background:var(--blue);border-color:var(--blue);color:#fff}
.xd-rec{background:#fffbe0;border:2px solid var(--gold);border-radius:16px;padding:11px 14px;margin-bottom:12px;min-width:0}
.xd-rec>b{display:block;font-size:12px;font-weight:900;color:#8a6d00;margin-bottom:4px}
.xd-rec .row{display:flex;align-items:center;gap:10px;padding:6px 0;border-top:1.5px dashed #f2d24b;min-width:0}
.xd-rec .row:first-of-type{border-top:0}
.xd-rec .row .tx{flex:1 1 auto;min-width:0;font-size:13.5px;font-weight:800;line-height:1.5}
.xd-rec .row .tx small{display:block;font-size:12px;color:var(--mut);font-weight:700}
.xd-rec .row button{flex:0 0 auto;border:0;border-radius:999px;background:var(--navy);color:#fff;font-weight:900;font-size:12.5px;padding:7px 12px;line-height:1.2}
.xd-rec .row button.done{background:#dcfce7;color:#166534}
.xd-list{display:grid;gap:10px;min-width:0}
.xd-card{background:#fff;border:2px solid var(--line);border-radius:18px;padding:12px 14px;min-width:0;box-shadow:0 4px 0 #eaf0ff}
.xd-card.best{border-color:var(--blue);box-shadow:0 0 0 3px #eaf0ff}
.xd-card.bad{opacity:.55}
.xd-h{display:flex;align-items:center;gap:8px;margin-bottom:5px;min-width:0}
.xd-h .dot{width:12px;height:12px;flex-basis:12px}
.xd-h b{font-weight:900;font-size:13px;color:var(--deep);white-space:nowrap}
.xd-h .cat{font-size:11.5px;font-weight:800;color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.xd-h .badge{margin-left:auto}
.badge.xd-good{background:#dcfce7;color:#166534}
.badge.xd-wait{background:#eef3ff;color:var(--mut)}
.badge.xd-bad{background:#fee2e2;color:#991b1b}
.xd-card p{font-size:15px;font-weight:800;line-height:1.55;overflow-wrap:anywhere}
.xd-card em,.xd-mini em{font-style:normal;background:linear-gradient(transparent 58%,var(--yellow) 58%);padding:0 1px}
.xd-ex{font-size:13.5px;font-weight:700;margin-top:3px;overflow-wrap:anywhere}
.xd-ev{font-size:12px;color:var(--mut);font-weight:700;margin-top:4px;overflow-wrap:anywhere}
.xd-acts{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px}
.xd-acts button{border:2px solid var(--blue);background:#fff;color:var(--blue);border-radius:999px;padding:5px 12px;font-weight:900;font-size:12.5px;line-height:1.3}
.xd-acts button.pri{background:var(--blue);color:#fff}
.xd-acts button.on{background:#dcfce7;border-color:#86efac;color:#166534}
.xd-acts .sp{flex:1}
.xd-acts button.q{border-color:var(--line);color:var(--mut)}
.xd-entry{display:flex;align-items:center;gap:12px;width:100%;background:#fff;border:2px solid var(--blue);border-radius:16px;padding:10px 14px;margin-bottom:12px;text-align:left;color:var(--navy);font:inherit}
.xd-entry .ico{width:26px;height:26px;flex:0 0 26px;color:var(--blue)}
.xd-entry span{flex:1 1 auto;min-width:0;font-size:13px;font-weight:700;color:var(--mut);line-height:1.5}
.xd-entry span b{display:block;font-size:14.5px;font-weight:900;color:var(--deep)}
.xd-entry i{font-style:normal;font-weight:900;color:var(--blue);font-size:20px}
/* レッスン中のシート */
.xd-lesson{margin-top:12px;background:#fff;border:2px solid var(--blue);border-radius:16px;padding:10px 12px;min-width:0}
.xd-lesson summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;font-weight:900;color:var(--deep);font-size:14.5px}
.xd-lesson summary::-webkit-details-marker{display:none}
.xd-lesson summary .ico{width:20px;height:20px;color:var(--blue)}
.xd-lesson summary small{margin-left:auto;font-size:12px;color:var(--mut);font-weight:800}
.xd-lesson[open] summary{margin-bottom:9px}
.xd-lesson .xd-sb input{padding-top:9px;padding-bottom:9px;font-size:16px}
.xd-lesson .xd-chips{margin:9px 0 6px}
.xd-mini{border-top:1.5px solid #eef2fb;padding:8px 0;min-width:0}
.xd-mini .h{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:900;color:var(--deep);min-width:0}
.xd-mini .h .badge{margin-left:auto;font-size:11px;padding:3px 9px}
.xd-mini p{font-size:14px;font-weight:800;line-height:1.5;margin-top:2px;overflow-wrap:anywhere}
.xd-mini .xex{font-size:12.5px;font-weight:700;color:var(--mut);overflow-wrap:anywhere}
.xd-mini button{margin-top:6px;border:0;border-radius:999px;background:var(--yellow);color:var(--deep);font-weight:900;font-size:12.5px;padding:6px 12px;line-height:1.3}
.xd-addl{display:block;width:100%;margin-top:8px;border:2px dashed var(--line);background:#f8faff;border-radius:12px;padding:8px;font-weight:900;font-size:13px;color:var(--deep)}
.xd-form .txt{margin-top:4px}
.xd-form .row2{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.xd-form .row2>*{min-width:0}
.brow.expl .ix{background:#dbeafe;color:var(--blue)}
.brow.expl{cursor:pointer}
@media(max-width:520px){
.xd-top .btn{padding:11px 13px;font-size:13px}
.xd-card p{font-size:14.5px}
.xd-form .row2{grid-template-columns:1fr}
.xd-acts .sp{flex-basis:100%;height:0}
.xd-acts button{padding:5px 11px}
}
`;
const stl=document.createElement("style");stl.textContent=css;document.head.appendChild(stl);

/* ===== 画面とナビを差し込む ===== */
const ICO=`<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect x="3.4" y="3.6" width="17.2" height="16.8" rx="2.4"/><path class="a" d="M3.4 12h17.2v6a2.4 2.4 0 0 1-2.4 2.4H5.8A2.4 2.4 0 0 1 3.4 18Z"/><path d="M3.4 12h17.2M10 7.6h4M10 16.2h4"/></svg>`;
const SICO=`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg>`;
const side=document.querySelector('aside .navbtn[data-tab="tips"]');
if(side){const b=document.createElement("button");b.className="navbtn";b.dataset.tab="explain";b.innerHTML=ICO+" 説明の引き出し";side.after(b)}
const sec=document.createElement("section");sec.className="screen";sec.id="screen-explain";
sec.innerHTML=`<div class="alert"><b>説明の引き出し</b>：文法名を打つと、前に他の生徒で効いた説明と例文が効いた順に出る。効いたかどうかは、その生徒の次の5分テストで自動で印がつく。</div>
<div class="xd-top"><label class="xd-sb">${SICO}<input id="xdQ" type="search" placeholder="文法名で探す（例：は と が／て形／敬語）" aria-label="説明を探す" enterkeyhint="search"></label><button class="btn" type="button" id="xdAdd">＋ 入れる</button></div>
<div class="xd-chips" id="xdChips"></div>
<div id="xdRec"></div>
<div class="xd-list" id="xdList"></div>
<p class="count-line" id="xdCount"></p>`;
const tips=document.getElementById("screen-tips");
(tips?tips.after(sec):document.querySelector("main .col").appendChild(sec));
/* スマホは下のタブがいっぱいなので、教え方チップスの上に入口の帯を置く（PCでも同じ帯が出る） */
if(tips){const a=document.createElement("button");a.type="button";a.className="xd-entry";a.innerHTML=`${ICO}<span><b>説明の引き出し</b>前に効いた説明と例文を、文法名で引き出す</span><i>›</i>`;
  const al=tips.querySelector(".alert");(al?al.after(a):tips.prepend(a));a.addEventListener("click",()=>go(""))}
if(!TABS.includes("explain"))TABS.push("explain");
document.querySelectorAll('[data-tab="explain"]').forEach(b=>b.addEventListener("click",()=>{switchTab("explain");render()}));

let catOn="";
function go(q,cat){switchTab("explain");$("xdQ").value=q||"";catOn=cat||"";render()}

function cardHTML(x,best,opt){
  const v=verdict(x),s=byName(x.st),D=load();
  const bcls=v.lv===2?"xd-good":v.lv===1?"xd-wait":"xd-bad",btx=v.lv===2?"効いた":v.lv===1?"判定待ち":"効かなかった";
  const pinned=Object.entries(D.pin).filter(([,id])=>id===x.id).map(([i])=>STUDENTS[+i]&&STUDENTS[+i].name).filter(Boolean);
  return `<div class="xd-card${best?" best":""}${v.lv===0?" bad":""}" data-id="${esc(x.id)}">
<div class="xd-h"><span class="dot" style="background:${s?s.color:"#94a3b8"}"></span><b>${esc(x.st)}${v.lv===2?"で効いた":v.lv===0?"では効かなかった":"に使った"}</b><span class="cat">${esc(x.cat)}</span><span class="badge ${bcls}">${btx}</span></div>
<p>${hl(x.text)}</p>${x.ex?`<div class="xd-ex">例文：${hl(x.ex)}</div>`:""}
<div class="xd-ev">${esc(v.label)} · ${md(x.date)} ${esc(x.src)}${x.seed?"":"（この端末で追加）"}${pinned.length?` · ${pinned.map(esc).join("・")}のブリーフに出す`:""}</div>
<div class="xd-acts"><button type="button" class="pri" data-a="board">板書用にコピー</button><button type="button" data-a="pin">ブリーフに出す</button><span class="sp"></span>${v.live?"":`<button type="button" class="q${D.mark[x.id]==="good"?" on":""}" data-a="good">効いた</button><button type="button" class="q${D.mark[x.id]==="bad"?" on":""}" data-a="bad">いまいち</button>`}${x.seed?"":`<button type="button" class="q" data-a="del">消す</button>`}</div></div>`;
}
function render(){
  const q=$("xdQ").value,t=tokens(q);
  let L=search(q);if(catOn)L=L.filter(x=>x.cat===catOn);
  const cats=[...new Set(all().map(x=>x.cat))];
  const top=L[0]?L[0].cat:"";
  const rel=t.length&&top?related(top).filter(c=>cats.includes(c)):[];
  $("xdChips").innerHTML=t.length&&rel.length?`<span class="lb">一緒に出やすい</span>`+rel.map(c=>`<button type="button" data-c="${esc(c)}">${esc(catLabel(c))}</button>`).join("")
    :`<button type="button" data-c="" class="${catOn?"":"on"}">すべて</button>`+cats.map(c=>`<button type="button" data-c="${esc(c)}" class="${catOn===c?"on":""}">${esc(catLabel(c))}</button>`).join("");
  $("xdChips").querySelectorAll("button").forEach(b=>b.addEventListener("click",()=>{if(t.length){$("xdQ").value=catLabel(b.dataset.c);catOn=""}else catOn=b.dataset.c;render()}));
  /* 近いレッスンへのおすすめ（7日以内・その生徒の間違いの種類に、ほかの生徒で効いた説明がある） */
  const lim=ago(-7),seen=new Set(),recs=[];
  EVENTS.filter(e=>!isPast(e)&&e.date<=lim).forEach(e=>{if(seen.has(e.st))return;seen.add(e.st);const s=STUDENTS[e.st],b=bestFor(s,true);
    if(b&&(!t.length||hit(b.x,t)))recs.push({e,s,b})});
  const D=load();
  $("xdRec").innerHTML=recs.length?`<div class="xd-rec"><b>近いレッスンで使えそう</b>${recs.slice(0,3).map(r=>`<div class="row"><div class="tx">${esc(r.s.name)}（${md(r.e.date)} ${hm(r.e.start)}）は「${esc(catLabel(r.b.cat))}」で止まり中<small>→ ${esc(r.b.x.st)}で効いた「${esc(short(r.b.x.text,26))}」</small></div><button type="button" class="${D.pin[r.s.idx]===r.b.x.id?"done":""}" data-pin="${r.s.idx}" data-id="${esc(r.b.x.id)}">${D.pin[r.s.idx]===r.b.x.id?"ブリーフに出す ✓":"ブリーフに出す"}</button></div>`).join("")}</div>`:"";
  $("xdRec").querySelectorAll("[data-pin]").forEach(b=>b.addEventListener("click",()=>{const D=load(),i=+b.dataset.pin;
    if(D.pin[i]===b.dataset.id)delete D.pin[i];else D.pin[i]=b.dataset.id;save(D);renderBrief(true);render();toast(D.pin[i]?STUDENTS[i].name+"の直前ブリーフに出す":"ブリーフから外した")}));
  $("xdList").innerHTML=L.length?L.map((x,i)=>cardHTML(x,i===0&&verdict(x).lv===2)).join("")
    :`<div class="empty">「${esc(q)}」の説明はまだ引き出しにない。授業で説明したら「＋ 入れる」かレッスン中の「板書から入れる」で残す。</div>`;
  bindCards($("xdList"));
  const n=all(),mine=n.filter(x=>!x.seed).length;
  $("xdCount").textContent=MINI?`${t.length||catOn?L.length+"件ヒット・":""}全${n.length}件（復習ノートの「今日の文法・言い直し」から自動で入れた分${mine?`＋この端末で入れた${mine}件`:""}）`:`${t.length||catOn?L.length+"件ヒット・":""}全${n.length}件（見本${n.length-mine}件は板書と10秒メモから切り出した想定の仮名データ${mine?`、この端末で入れた${mine}件`:""}）`;
}
function bindCards(root){
  root.querySelectorAll(".xd-card").forEach(c=>{const id=c.dataset.id,x=all().find(y=>y.id===id);if(!x)return;
    c.querySelectorAll("[data-a]").forEach(b=>b.addEventListener("click",()=>{const a=b.dataset.a,D=load();
      if(a==="board"){const t=plain(x.text)+(x.ex?"\n例："+plain(x.ex):"");if(navigator.clipboard)navigator.clipboard.writeText(t).catch(()=>{});toast("説明と例文をコピーした（レッスン中はシートの「板書に出す」で直接入る）");return}
      if(a==="pin")return pickPin(x);
      if(a==="good"||a==="bad"){D.mark[id]=D.mark[id]===a?undefined:a;if(!D.mark[id])delete D.mark[id];save(D);render();renderBrief(true);return}
      if(a==="del"){D.added=D.added.filter(y=>y.id!==id);Object.keys(D.pin).forEach(k=>{if(D.pin[k]===id)delete D.pin[k]});save(D);render();renderBrief(true);toast("消した")}
    }))});
}
/* ブリーフに出す：その説明の種類で止まっている生徒を上に並べて選ぶ */
function pickPin(x){
  const D=load(),up=STUDENTS.filter(s=>s.nextE).sort((a,b)=>(b.mistakes.includes(x.cat)-a.mistakes.includes(x.cat))||(evKey(a.nextE)<evKey(b.nextE)?-1:1));
  openPanel(`<div class="khead"><div><h3>ブリーフに出す</h3><p>選んだ生徒の直前ブリーフに、この説明が出る</p></div></div>
<div class="kbody xd-mini" style="border-top:2px solid var(--line);margin:10px 0"><p>${hl(x.text)}</p>${x.ex?`<div class="xex">例文：${hl(x.ex)}</div>`:""}</div>`+
    up.map(s=>`<button type="button" class="pickrow" data-st="${s.idx}"><span class="dot" style="background:${s.color}"></span><b>${esc(s.name)}</b>${s.mistakes.includes(x.cat)?`<span class="badge pending">${esc(catLabel(x.cat))}で止まり中</span>`:""}<span class="badge ${D.pin[s.idx]===x.id?"done":"next"}">${D.pin[s.idx]===x.id?"出す ✓":s.next}</span></button>`).join(""));
  $("spanel").querySelectorAll(".pickrow").forEach(b=>b.addEventListener("click",()=>{const D=load(),i=+b.dataset.st;
    if(D.pin[i]===x.id)delete D.pin[i];else D.pin[i]=x.id;save(D);closeSheet();renderBrief(true);if($("screen-explain").classList.contains("on"))render();
    toast(D.pin[i]?STUDENTS[i].name+"の直前ブリーフに出す":"ブリーフから外した")}));
}
/* ＋ 入れる（手で入れる。レッスン中の「板書から入れる」も同じ形） */
function formHTML(v){
  const catOpt=CATS.map(c=>`<option ${v.cat===c?"selected":""}>${esc(c)}</option>`).join("")+`<option value="" ${v.cat?"":"selected"}>その他（検索語で探す）</option>`;
  return `<div class="xd-form"><span class="field">何の説明？</span><div class="row2"><select class="txt" id="xfCat">${catOpt}</select><input class="txt" id="xfG" placeholder="検索語（例：は が）" value="${esc(v.g||"")}"></div>
<span class="field">どう説明した？（[ ]で囲むと黄色の線）</span><textarea class="txt" id="xfText" placeholder="例：[は]はスポットライト、[が]は新しく出てきたもの">${esc(v.text||"")}</textarea>
<span class="field">例文</span><input class="txt" id="xfEx" placeholder="例：ピカチュウ[が]出てきた。" value="${esc(v.ex||"")}">
<div class="row2"><div><span class="field">生徒</span><select class="txt" id="xfSt">${STUDENTS.map(s=>`<option value="${esc(s.name)}" ${v.st===s.name?"selected":""}>${esc(s.name)}</option>`).join("")}</select></div><div><span class="field">出どころ</span><select class="txt" id="xfSrc">${["板書","10秒メモ","手で入力"].map(o=>`<option ${v.src===o?"selected":""}>${o}</option>`).join("")}</select></div></div></div>`;
}
function readForm(root){
  const g=id=>root.querySelector("#"+id);const text=g("xfText").value.trim();if(!text){toast("説明を1行入れて");g("xfText").focus();return null}
  return {id:"u"+Date.now().toString(36),st:g("xfSt").value,cat:g("xfCat").value||"その他",g:g("xfG").value.trim(),text,ex:g("xfEx").value.trim(),src:g("xfSrc").value,date:liveNow().ds};
}
function addEntry(x){const D=load();D.added.push(x);save(D);renderBrief(true)}
function openAdd(v){
  openPanel(`<div class="khead"><div><h3>引き出しに入れる</h3><p>効いたかどうかは、その生徒の次の5分テストで自動で印がつく</p></div></div>${formHTML(v||{src:"手で入力"})}
<div class="btnrow"><button type="button" class="btn ghost" id="xfCancel">やめる</button><button type="button" class="btn" id="xfSave">引き出しに入れる</button></div>`);
  $("xfCancel").addEventListener("click",closeSheet);
  $("xfSave").addEventListener("click",()=>{const x=readForm($("spanel"));if(!x)return;addEntry(x);closeSheet();go("",x.cat);toast("引き出しに入れた")});
}
$("xdAdd").addEventListener("click",()=>openAdd());
let tq;$("xdQ").addEventListener("input",()=>{catOn="";clearTimeout(tq);tq=setTimeout(render,80)});

/* ===== レッスン中のシート（index.html の startLesson から呼ぶ） ===== */
function lessonHTML(st){
  const s=STUDENTS[st];
  return `<details class="xd-lesson" id="xdL"><summary>${ICO}説明の引き出し<small>文法名で探す</small></summary>
<label class="xd-sb">${SICO}<input id="xdLQ" type="search" placeholder="例：は と が" aria-label="説明を探す" enterkeyhint="search"></label>
<div class="xd-chips">${s.mistakes.map(c=>`<button type="button" data-q="${esc(catLabel(c))}">${esc(catLabel(c))}</button>`).join("")}</div>
<div id="xdLR"></div>
<button type="button" class="xd-addl" id="xdLAdd">＋ 板書の最後の行を引き出しに入れる</button>
<div id="xdLF"></div></details>`;
}
function bindLesson(st,api){
  const s=STUDENTS[st],R=$("xdLR"),Q=$("xdLQ");if(!R)return;
  const draw=()=>{const q=Q.value.trim(),L=(q?search(q):all().filter(x=>s.mistakes.includes(x.cat)).sort((a,b)=>score(b)-score(a))).filter(x=>verdict(x).lv>0).slice(0,3);
    R.innerHTML=L.length?L.map(x=>{const v=verdict(x);return `<div class="xd-mini" data-id="${esc(x.id)}"><div class="h"><span class="dot" style="background:${(byName(x.st)||{}).color||"#94a3b8"}"></span>${esc(x.st)}${v.lv===2?"で効いた":"に使った"}<span class="badge ${v.lv===2?"xd-good":"xd-wait"}">${esc(v.label.replace("次の5分テスト","テスト").replace(/^10秒メモ「.*」$/,"10秒メモ"))}</span></div><p>${hl(x.text)}</p>${x.ex?`<div class="xex">例文：${hl(x.ex)}</div>`:""}<button type="button">板書に出す</button></div>`}).join("")
      :`<p class="count-line" style="margin:4px 0">${q?"「"+esc(q)+"」の説明はまだない":"この生徒の間違いの種類に合う説明はまだない"}</p>`;
    R.querySelectorAll(".xd-mini button").forEach(b=>b.addEventListener("click",()=>{const x=all().find(y=>y.id===b.closest(".xd-mini").dataset.id);
      api.add(plain(x.text));if(x.ex)api.add("例："+plain(x.ex));b.textContent="板書に出した ✓";b.disabled=true;toast("説明と例文を板書に入れた")}))};
  Q.addEventListener("input",draw);
  $("xdL").querySelectorAll("[data-q]").forEach(b=>b.addEventListener("click",()=>{Q.value=b.dataset.q;draw()}));
  $("xdLAdd").addEventListener("click",()=>{const items=api.items(),last=items[items.length-1]||"";
    $("xdLF").innerHTML=formHTML({st:s.name,cat:s.mistakes.find(c=>CATS.includes(c))||"",text:last,src:"板書"})+`<div class="btnrow"><button type="button" class="btn" id="xfLSave">引き出しに入れる</button></div>`;
    $("xfLSave").addEventListener("click",()=>{const x=readForm($("xdLF"));if(!x)return;addEntry(x);$("xdLF").innerHTML="";draw();toast("引き出しに入れた（次の5分テストで印がつく）")})});
  draw();
}

/* ===== 直前ブリーフの1行（index.html の renderBrief から呼ぶ） ===== */
let briefCat="";
function briefRow(s){
  const b=bestFor(s);if(!b){briefCat="";return null}
  briefCat=b.cat;
  return b.pinned?["expl","説明の引き出し："+short(b.x.text,30),`${b.x.st}で${verdict(b.x).lv===2?"効いた":"使った"}説明・押すと開く`]
    :["expl","効いた説明あり："+catLabel(b.cat),`${b.x.st}で効いた「${short(b.x.text,22)}」・押すと開く`];
}
$("brief").addEventListener("click",e=>{if(e.target.closest(".brow.expl"))go(catLabel(briefCat))});

window.EXPLAIN={lessonHTML,bindLesson,briefRow,open:go};
renderBrief(true);
if((window.RV_HASH||location.hash)==="#explain"){switchTab("explain");render()}
})();
