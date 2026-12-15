/* Sensei Desk「今日の段取り」（出し直し5案の案1・2026-12-15 ユウキ決定）。
   直前ブリーフの下に、その回の流れ（ブロック）を自動で組む。
   材料は今ある記録だけ：5分テスト（testStats）・道のり（roadState）・10秒メモ（lastMemoFor）・
   カルテ（recent/homework/works）・前回のやり残し（この端末の localStorage）。
   レッスン中は「今どこ・残り何分」だけを静かに出す（音・通知なし）。
   ブロックは ↑↓ で入れ替え、× で削除、＋5分ずらす／次のブロックへ、で組み直しは数秒。
   終わったら「どこまでできたか」を残し、やり残しは次回の段取りの先頭（本題の前半）に回る。
   生徒ごとの「いつもの型」は「この型を覚える」で保存できる。生徒の画面には何も出ない。 */
(function(){
if(typeof STUDENTS==="undefined")return;
const KEY="jugyo-plan";
const load=()=>{const d=loadJ(KEY,{});return {carry:d.carry||{},tmpl:d.tmpl||{},done:d.done||{}}};
const save=d=>localStorage.setItem(KEY,JSON.stringify(d));
const css=document.createElement("style");
css.textContent=`
.plan{margin-top:14px;border-top:1px dashed #c9d4e8;padding-top:12px}
.plan h4{margin:0 0 8px;font-size:14px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.plan h4 .now{margin-left:auto;font-size:13px;background:#0b2a7a;color:#fff;border-radius:999px;padding:3px 12px}
.plan h4 .now b{font-size:16px}
.pblk{display:flex;gap:10px;align-items:flex-start;padding:8px 10px;border:1px solid #dbe3f2;border-radius:10px;margin:6px 0;background:#fff;color:#14213d;text-align:left}
.pblk.cur{border-color:#f5c400;background:#fffbe6;box-shadow:0 0 0 2px #ffe45c inset}
.pblk.fin{opacity:.45}
.pblk .pt{font-weight:700;font-size:13px;min-width:44px;padding-top:2px}
.pblk .pb{flex:1;min-width:0}
.pblk .pb b{display:block;font-size:14.5px}
.pblk .pb span{font-size:12.5px;color:#5b6b85}
.pblk .pa{display:flex;gap:2px}
.pblk .pa button{border:1px solid #dbe3f2;background:#f6f8fc;border-radius:8px;width:28px;height:28px;cursor:pointer;font-size:13px;line-height:1}
.plan .prow{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.plan .prow .btn{flex:1;min-width:120px}
.plan .pcarry{font-size:12.5px;color:#8a6d00;background:#fff6cf;border-radius:8px;padding:6px 10px;margin:6px 0}
@media(max-width:640px){.pblk .pt{min-width:38px}.plan h4 .now{margin-left:0}}`;
document.head.appendChild(css);

/* その回の段取りを組む。dur（分）に合わせて配分する */
function compose(e,s){
  const d=load(),ts=testStats(e.st),qm=typeof lastMemoFor==="function"?lastMemoFor(e.st):null;
  let R=null;try{R=roadState(s)}catch(_){}
  const carry=(d.carry[s.name]||[]).slice();
  const tmpl=d.tmpl[s.name];
  const total=e.dur||50;
  const testMin=(ts.on&&ts.deck>0)?Math.min(5,Math.max(3,Math.round(total*.1))):0;
  const talkMin=Math.round(total*.3),mainMin=Math.round(total*.4),sumMin=Math.max(3,Math.round(total*.06));
  const roleMin=Math.max(0,total-testMin-talkMin-mainMin-sumMin);
  const roadTxt=R?("道のり "+(R.cur+1)+"/"+R.steps.length+"「"+R.steps[R.cur][0]+"」"):"";
  let blocks=[];
  if(testMin)blocks.push({k:"test",min:testMin,t:"まちがい5分テスト",
    sub:(ts.no?("前回「まだ」"+ts.no+"問をもう一度・"):"")+ts.deck+"問"});
  blocks.push({k:"talk",min:talkMin,t:"雑談"+(s.works&&s.works[0]?("："+s.works[0]):""),
    sub:(qm&&qm.voice?("前回のひとこと「"+qm.voice+"」"):(s.recent?("前回の続き："+s.recent):"週末・最近の話"))+"・話す割合の目標60%"});
  blocks.push({k:"main",min:mainMin,t:"本題"+(carry.length?("：やり残し「"+carry[0]+"」から"):(s.homework?("："+s.homework):"")),
    sub:[roadTxt,s.mistakes&&s.mistakes[0]?("注意："+s.mistakes[0]):""].filter(Boolean).join("・")||"前回の続きから"});
  if(roleMin>0)blocks.push({k:"role",min:roleMin,t:"ロールプレイ・練習",
    sub:s.goal?("目的「"+s.goal+"」に合わせて"):"本題を実際に使う"});
  blocks.push({k:"sum",min:sumMin,t:"まとめ・次回の予告",sub:"終わったら10秒メモ"});
  if(tmpl&&tmpl.length){ /* いつもの型：種類と配分だけ覚えていて、中身は毎回自動 */
    const byK={};blocks.forEach(b=>byK[b.k]=b);
    const ordered=tmpl.map(x=>byK[x.k]?Object.assign({},byK[x.k],{min:x.min}):null).filter(Boolean);
    blocks.forEach(b=>{if(!ordered.find(o=>o.k===b.k))ordered.splice(ordered.length-1,0,b)});
    blocks=ordered;
  }
  return {blocks,carry};
}

/* 実行中の状態（この画面だけ）。key=生徒名+日付+開始 */
let run=null; /* {key,blocks,carry,idx,blockEnd,started,shift} */
function briefHTML(e,s){
  const key=s.name+"@"+e.date+"@"+e.start;
  if(!run||run.key!==key){const c=compose(e,s);run={key,blocks:c.blocks,carry:c.carry,idx:-1,blockEnd:0,shift:0,e,s}}
  let t=e.start+run.shift;
  const rows=run.blocks.map((b,i)=>{
    const st=t;t+=b.min;
    const cls=run.idx<0?"":(i<run.idx?" fin":(i===run.idx?" cur":""));
    return `<div class="pblk${cls}" data-pblk="${i}"><span class="pt">${hm(st)}</span>
<div class="pb"><b>${esc(b.t)}</b><span>${b.min}分${b.sub?"・"+esc(b.sub):""}</span></div>
<span class="pa"><button type="button" data-pup="${i}" aria-label="上へ">↑</button><button type="button" data-pdn="${i}" aria-label="下へ">↓</button><button type="button" data-pdel="${i}" aria-label="削除">×</button></span></div>`;
  }).join("");
  const live=run.idx>=0&&run.idx<run.blocks.length;
  return `<div class="plan" id="todayPlan"><h4>今日の段取り（${e.dur}分）
${live?`<span class="now">いま・${esc(run.blocks[run.idx].t.split("：")[0])} <b data-plan-left></b></span>`:""}</h4>
${run.carry.length?`<div class="pcarry">前回のやり残し（自動で入った）：<b>${esc(run.carry.join("／"))}</b></div>`:""}
${rows}
<div class="prow">
${live?`<button type="button" class="btn" data-pnext>次のブロックへ</button>
<button type="button" class="btn ghost" data-pshift>＋5分ずらす</button>
<button type="button" class="btn ghost" data-pfinish>レッスン終了・どこまでできたか</button>`
:`<button type="button" class="btn" data-pstart>段取りスタート</button>
<button type="button" class="btn ghost" data-ptmpl>この型を覚える</button>`}
</div></div>`;
}
function tick(){
  if(!run||run.idx<0)return;
  const el=document.querySelector("[data-plan-left]");if(!el)return;
  const left=Math.max(0,Math.ceil((run.blockEnd-Date.now())/60000));
  el.textContent="このブロック残り"+left+"分";
}
setInterval(tick,1000);
function rerender(){if(typeof renderBrief==="function")renderBrief(true);tick()}
function bind(e,s){
  const box=document.getElementById("todayPlan");if(!box)return;
  const on=(sel,fn)=>box.querySelectorAll(sel).forEach(b=>b.addEventListener("click",()=>fn(+b.dataset.pup||+b.dataset.pdn||+b.dataset.pdel||0)));
  on("[data-pup]",i=>{if(i>0){[run.blocks[i-1],run.blocks[i]]=[run.blocks[i],run.blocks[i-1]];rerender()}});
  on("[data-pdn]",i=>{if(i<run.blocks.length-1){[run.blocks[i+1],run.blocks[i]]=[run.blocks[i],run.blocks[i+1]];rerender()}});
  on("[data-pdel]",i=>{run.blocks.splice(i,1);rerender()});
  const q=sel=>box.querySelector(sel);
  if(q("[data-pstart]"))q("[data-pstart]").addEventListener("click",()=>{
    run.idx=0;run.blockEnd=Date.now()+run.blocks[0].min*60000;rerender();toast("段取りスタート："+run.blocks[0].t)});
  if(q("[data-ptmpl]"))q("[data-ptmpl]").addEventListener("click",()=>{
    const d=load();d.tmpl[s.name]=run.blocks.map(b=>({k:b.k,min:b.min}));save(d);
    toast(s.name+"の「いつもの型」を覚えた")});
  if(q("[data-pnext]"))q("[data-pnext]").addEventListener("click",()=>{
    run.idx++;
    if(run.idx>=run.blocks.length){finish(e,s);return}
    run.blockEnd=Date.now()+run.blocks[run.idx].min*60000;rerender()});
  if(q("[data-pshift]"))q("[data-pshift]").addEventListener("click",()=>{
    run.shift+=5;run.blockEnd+=5*60000;rerender();toast("後ろを5分ずらした")});
  if(q("[data-pfinish]"))q("[data-pfinish]").addEventListener("click",()=>finish(e,s));
  tick();
}
function finish(e,s){
  const rest=run.blocks.slice(Math.max(0,run.idx)).filter(b=>b.k!=="sum").map(b=>b.t.replace(/^本題：やり残し「|」から$/g,""));
  const d=load();
  d.carry[s.name]=rest.length?rest.slice(0,3):[];
  if(!d.carry[s.name].length)delete d.carry[s.name];
  d.done[run.key]={at:new Date().toISOString(),did:run.blocks.slice(0,Math.max(0,run.idx)).map(b=>b.t),rest};
  save(d);
  const did=run.blocks.length-rest.length;
  run.idx=run.blocks.length;rerender();
  toast(rest.length?("やり残し"+rest.length+"件は次回の段取りへ回した"):("段取りを全部できた（"+did+"ブロック）"));
  if(typeof openQuickMemo==="function")setTimeout(()=>openQuickMemo(e),600);
}
window.PLAN={briefHTML,bind,compose};
if(typeof renderBrief==="function")renderBrief(true);
})();
