/* 復習ノート本体（合言葉つき暗号化ページ）を、Sensei Desk「復習ノート」タブの中でそのまま読む（案1）。
   対応表 window.REVIEW_ARCHIVE は mini 実名版だけに注入される（build_site.py が
   ~/jugyo-log/data/review-archive.json から生成）。公開版には対応表が無いので何も出ない。
   Sensei Deskは http 配信でブラウザ側の復号（crypto.subtle）が使えないため、
   復号は mini サーバー側（/api/notebook*・マスター合言葉）で行い、中身だけを受け取る。
   マスター合言葉はこの端末の localStorage にだけ保存する。生徒側の合言葉必須はそのまま。 */
(function(){
const ARCH=window.REVIEW_ARCHIVE||{};
const LS="jl_master_pass";
const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const css=`
.ra-box{background:#fff;border:2px solid var(--line);border-radius:20px;padding:14px;margin-bottom:14px;box-shadow:0 5px 0 #eaf0ff;min-width:0}
.ra-head{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px}
.ra-head b{font-size:17px;font-weight:900;color:var(--deep)}
.ra-pill{font-size:11.5px;font-weight:900;border-radius:999px;padding:2px 10px;background:#dcfce7;color:#166534}
.ra-pill.wait{background:#fff8d6;color:#713f12}
.ra-open{margin-left:auto;font-size:13px;font-weight:900;color:var(--blue);text-decoration:none}
.ra-form{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}
.ra-form input{flex:1 1 220px;min-width:0;border:2px solid var(--line);border-radius:12px;padding:10px 12px;font:700 14px ui-monospace,SFMono-Regular,monospace;color:var(--navy);background:#fffdf4}
.ra-form button{border:0;border-radius:999px;padding:10px 18px;font-weight:900;font-size:14px;background:var(--blue);color:#fff;box-shadow:0 3px 0 var(--navy)}
.ra-note{font-size:12.5px;color:var(--mut);font-weight:700;margin-top:8px}
.ra-err{color:#b91c1c;font-weight:800;font-size:13.5px;margin:6px 0}
.ra-forget{background:none;border:0;color:var(--mut);text-decoration:underline;font:inherit;font-size:12px;cursor:pointer;padding:0}
.ra-view{border:2px solid var(--line);border-radius:14px;background:#fffdf4;max-height:78dvh;overflow:auto;min-width:0}
@media(max-width:820px){.ra-box{padding:10px}.ra-view{max-height:72dvh}}
`;
const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);
const urlOf=a=>"https://yukitchy.github.io/booking-trends-board/notes/"+a.token+"/";
const saved=()=>{try{return localStorage.getItem(LS)||""}catch(e){return""}};
async function api(path,body){
  const r=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json","X-Jugyo":"1"},body:JSON.stringify(body)});
  const j=await r.json().catch(()=>({ok:false,error:"HTTP "+r.status}));
  if(!j.ok)throw new Error(j.error||("HTTP "+r.status));
  return j;
}
/* 生徒ページ（review_archive.tpl.html）と同じ見た目の部品。shadow DOM の中だけに効く */
const NOTE_CSS=`
:host{font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;color:#12275e;line-height:1.7;display:block}
*{box-sizing:border-box}
.page{max-width:760px;margin:0 auto;padding:22px 16px 40px}
.hero{display:block;width:100%;text-align:left;text-decoration:none;background:#12275e;color:#fff;border:0;border-radius:22px;padding:20px;margin-top:16px;box-shadow:0 6px 0 #b9cdf7;cursor:pointer;font:inherit}
.hero .no{display:block;font:900 13px/1.3 ui-monospace,monospace;color:#ffe45c;letter-spacing:.06em}
.hero .h{font-weight:900;font-size:24px;line-height:1.35;margin-top:8px}
.hero .m{font-size:13.5px;color:#b9cdf7;margin-top:6px;font-weight:700}
.hero .bt{display:flex;align-items:center;justify-content:center;background:#ffe45c;color:#12275e;font-weight:900;font-size:16.5px;border-radius:999px;padding:14px 0;margin-top:16px}
.lbl2{display:block;font-size:12.5px;font-weight:900;color:#8a6d00;letter-spacing:.06em;margin-top:28px}
.mo{display:flex;align-items:center;gap:10px;font-weight:900;font-size:18px;color:#0b2a7a;margin:16px 0 4px}
.mo::after{content:"";flex:1;height:2px;background:#e6edff}
.mo small{font:800 13px/1 ui-monospace,monospace;color:#2563eb}
.ln{display:flex;align-items:center;gap:12px;width:100%;text-align:left;background:#fff;border:2px solid #dbe6ff;border-radius:18px;padding:12px 14px;margin-top:9px;box-shadow:0 4px 0 #eaf0ff;cursor:pointer;font:inherit}
.ln .d{flex:none;width:52px;text-align:center;font:900 26px/1 ui-monospace,monospace;color:#2563eb}
.ln .d small{display:block;font-size:11.5px;color:#7d8db5;margin-top:4px}
.ln .h{flex:1;min-width:0;font-weight:900;font-size:16px;line-height:1.4;color:#0b2a7a}
.ln .h small{display:block;font-weight:700;font-size:12.5px;color:#7d8db5;margin-top:2px}
.ln .ar{flex:none;width:40px;height:40px;border-radius:50%;background:#2563eb;color:#fff;display:grid;place-items:center;font-weight:900;font-size:20px}
.ghost{border:2px dashed #b9cdf7;border-radius:16px;padding:14px;color:#7d8db5;font-size:13px;font-weight:700;text-align:center;margin-top:12px}
details.omk{margin-top:26px}
details.omk summary{list-style:none;display:flex;align-items:center;gap:9px;background:#fff8cc;border-radius:999px;padding:10px 16px;font-size:14px;font-weight:800;color:#5b4a00;cursor:pointer}
details.omk summary::-webkit-details-marker{display:none}
details.omk summary i{font-style:normal;flex:none;width:22px;height:22px;border-radius:50%;background:#2563eb;color:#fff;display:grid;place-items:center;font-size:13px}
details.omk summary span{flex:1}
details.omk .nx{margin-top:10px}
.lbar{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
.back{border:0;background:none;font:inherit;font-weight:800;font-size:14px;color:#2563eb;cursor:pointer;padding:0}
.tg2{display:flex;gap:6px}
.tg2 button{display:inline-flex;align-items:center;justify-content:center;height:34px;min-width:34px;padding:0 10px;border-radius:999px;font:800 13px/1 inherit;border:2px solid #dbe6ff;background:#fff;color:#12275e;cursor:pointer}
/* 言語切り替えノート：初回だけ右上ボタンから出す吹き出し（案1 ボタン吹き出し） */
.lbar{position:relative}
.langhint{position:absolute;top:44px;right:0;width:190px;background:#12275e;color:#fff;border-radius:13px;padding:10px 12px;font-weight:800;font-size:12.5px;line-height:1.55;box-shadow:0 8px 20px rgba(18,39,94,.3);z-index:5;opacity:0;transform:translateY(-4px);transition:opacity .35s,transform .35s;pointer-events:none}
.langhint:before{content:"";position:absolute;top:-7px;right:34px;border:7px solid transparent;border-bottom-color:#12275e;border-top:0}
.langhint small{display:block;color:#ffe45c;font-weight:800;margin-top:3px}
.langhint.show{opacity:1;transform:none}
.tg2.pulse button{animation:langpulse 1.1s ease-out 2}
@keyframes langpulse{0%{box-shadow:0 0 0 0 rgba(255,228,92,.95)}100%{box-shadow:0 0 0 10px rgba(255,228,92,0)}}

.tg2 button[aria-pressed=true]{background:#2563eb;border-color:#2563eb;color:#fff}
.hd5{margin-bottom:6px}
.hd5 .hero5{display:flex;gap:14px;align-items:stretch}
.hd5 .cal{flex:0 0 78px;background:#2563eb;border-radius:16px;color:#fff;text-align:center;padding:10px 0 9px;display:flex;flex-direction:column;justify-content:center;align-items:center}
.hd5 .cal small{font-weight:800;font-size:11.5px;color:#ffe45c;line-height:1}
.hd5 .cal b{font:900 36px/1 ui-monospace,monospace;margin-top:6px}
.hd5 .cal span{font-weight:800;font-size:11.5px;opacity:.85;line-height:1;margin-top:6px}
.hd5 .tt{align-self:center;min-width:0}
.hd5 .tt small{display:block;font-weight:800;font-size:12.5px;color:#8a6d00}
.hd5 .tt h2{font-size:20px;font-weight:900;color:#0b2a7a;line-height:1.35;margin:3px 0 0}
.hd5 .stats5{display:flex;margin-top:14px;border-top:2px solid #12275e;border-bottom:2px solid #12275e}
.hd5 .stats5 div{flex:1;text-align:center;padding:9px 0;border-left:1.5px solid #dbe6ff}
.hd5 .stats5 div:first-child{border-left:0}
.hd5 .stats5 b{display:block;font:900 19px/1.1 ui-monospace,monospace;color:#2563eb}
.hd5 .stats5 span{display:block;font-size:11px;font-weight:800;color:#5b6b93;margin-top:4px}
.loading{padding:36px 0;text-align:center;color:#5b6b93;font-weight:700}
.nofuri rt{visibility:hidden}
`;
window.RA={
  has:name=>!!ARCH[name],
  info:name=>ARCH[name]||null,
  mount(el,name){
    const a=ARCH[name];if(!a||!el)return;
    let DATA=null,curAudio=null,chain=false;
    const audioCache={};
    el.innerHTML=`<div class="ra-box">
<div class="ra-head"><b>復習ノート本体</b><span class="ra-pill wait" id="raPill">読み込み中</span>
<a class="ra-open" href="${urlOf(a)}" target="_blank" rel="noopener">別タブで開く ↗</a></div>
<div id="raBody"></div>
<div class="ra-note" id="raNote"></div></div>`;
    const body=el.querySelector("#raBody"),pill=el.querySelector("#raPill"),note=el.querySelector("#raNote");
    const view=document.createElement("div");view.className="ra-view";
    const shadow=view.attachShadow({mode:"open"});
    function setNote(){
      note.innerHTML=saved()
        ?`生徒ページと同じ中身をこの画面の中で表示している。マスター合言葉はこの端末に保存済みで、どの生徒のノートも入力なしで開く。<button type="button" class="ra-forget" id="raForget">この端末から消す</button>`
        :"一度入れれば、この端末ではどの生徒のノートも入力なしで開く。";
      const fg=note.querySelector("#raForget");
      if(fg)fg.addEventListener("click",()=>{try{localStorage.removeItem(LS)}catch(e){}DATA=null;ask();});
    }
    function ask(err){
      pill.textContent="マスター合言葉が未入力";pill.classList.add("wait");
      body.innerHTML=`<form class="ra-form" id="raForm"><input id="raPw" type="password" autocomplete="current-password" autocapitalize="none" autocorrect="off" spellcheck="false" placeholder="マスター合言葉を一度だけ入れる" aria-label="マスター合言葉"><button type="submit">解錠して読む</button></form>${err?`<div class="ra-err">${esc(err)}</div>`:""}`;
      setNote();
      body.querySelector("#raForm").addEventListener("submit",ev=>{ev.preventDefault();
        const v=body.querySelector("#raPw").value.trim();if(!v)return;
        try{localStorage.setItem(LS,v)}catch(e){}
        load();});
    }
    async function load(){
      const mp=saved();if(!mp)return ask();
      pill.textContent="解錠中";pill.classList.add("wait");
      body.innerHTML="";body.appendChild(view);
      shadow.innerHTML=`<style>${NOTE_CSS}</style><div class="page"><div class="loading">ひらいています…</div></div>`;
      setNote();
      try{
        DATA=(await api("/api/notebook",{name,master:mp})).notebook;
        pill.textContent="マスター解錠済み";pill.classList.remove("wait");
        top_();
      }catch(e){
        if(/ちがう/.test(e.message)){try{localStorage.removeItem(LS)}catch(_){}ask("マスター合言葉がちがうみたいやぁん");}
        else ask("読み込めなかった：" + e.message);
      }
    }
    const no=i=>DATA.entries.length-i;
    function shell(inner){
      const css=DATA.css.replace(/^body\{/m,":host{").replace(/body\.nofuri/g,".nofuri");
      shadow.innerHTML=`<style>${NOTE_CSS}\n${css}</style><div class="page">${inner}</div>`;
      view.scrollTop=0;
    }
    function top_(){
      stopAudio();
      const E=DATA.entries,L0=E[0];
      const hero=L0?`<button type="button" class="hero" data-open="${L0.id}"><span class="no">いちばん新しい回 · 第${no(0)}回 · ${esc(L0.date_label)}</span><div class="h">${esc(L0.title)}</div><div class="m">${L0.minutes}分 · 読み物 ${esc(L0.audio_total)} · 単語 ${L0.words}</div><div class="bt">この回をひらく ▶</div></button>`:"";
      const months=[];E.forEach((m,i)=>{const k=m.id.slice(0,7);let g=months.find(x=>x.k===k);if(!g)months.push(g={k,items:[]});g.items.push([m,i]);});
      const arch=months.map(g=>{const [y,mo]=g.k.split("-").map(Number);
        return `<div class="mo">${y}年${mo}月<small>${g.items.length}回</small></div>`+g.items.map(([m,i])=>
          `<button type="button" class="ln" data-open="${m.id}"><span class="d">${+m.id.slice(8)}<small>${mo}月</small></span><span class="h">${esc(m.title)}<small>第${no(i)}回 · ${m.minutes}分 · 読み物 ${esc(m.audio_total)}</small></span><span class="ar" aria-hidden="true">›</span></button>`).join("");}).join("");
      shell(`<header><h1>${esc(DATA.title)}<small>${esc(DATA.title_en)}</small></h1><div class="meta">毎回ここに足していきます<br>いちばん新しい回が上</div></header>${hero}<span class="lbl2">レッスンのアーカイブ · Lesson archive</span>${arch}<div class="ghost">次の回はここに増えます</div><details class="omk"><summary><i>？</i><span>おまけ：次のレッスンで聞きたいこと</span><b>▾</b></summary>${DATA.next}</details><p class="howto" style="margin-top:22px">${esc(DATA.start)}</p>`);
      shadow.querySelectorAll("[data-open]").forEach(b=>b.addEventListener("click",()=>lesson(b.dataset.open)));
    }
    function stopAudio(){if(curAudio){curAudio.pause();curAudio=null;}
      shadow.querySelectorAll(".play,.pall").forEach(b=>b.classList.remove("on"));
      shadow.querySelectorAll(".ch").forEach(c=>c.classList.remove("reading"));}
    async function lesson(id){
      const m=DATA.entries.find(x=>x.id===id);if(!m)return top_();
      shell(`<div class="loading">ひらいています…</div>`);
      let L;
      try{L=(await api("/api/notebook-lesson",{name,master:saved(),id})).lesson;}
      catch(e){shell(`<div class="loading">読み込めなかった：${esc(e.message)}</div>`);return;}
      const i=DATA.entries.indexOf(m),T=DATA.entries.length;
      shell(`<div class="lbar"><button type="button" class="back" id="raBack">← アーカイブ</button>
<div class="tg2"><button id="tfuri" aria-pressed="true" title="ふりがな" aria-label="ふりがな">あ</button><button id="ten" aria-pressed="false" title="English ぜんぶ開く" aria-label="English">EN</button></div></div>
<article class="ent">${L.body}</article>`);
      const art=shadow.querySelector("article"),eh=art.querySelector(".eh");
      const ttl=eh?eh.innerHTML:esc(m.title);
      [art.querySelector(".dt"),eh,art.querySelector(".chips")].forEach(x=>x&&x.remove());
      const [,mo,dd]=m.id.split("-").map(Number);
      const st=[[m.audio_total,"読み物"],[m.words,"ことば"],[m.fixes,"言い直し"],[(m.chips||[]).length||"","文法"]]
        .filter(x=>x[0]!==undefined&&x[0]!==""&&x[0]!==null);
      const hd=document.createElement("div");hd.className="hd5";
      hd.innerHTML=`<div class="hero5"><div class="cal"><small>${mo}月</small><b>${dd}</b><span>${m.minutes}分</span></div><div class="tt"><small>第${no(i)}回 / 全${T}回</small><h2>${ttl}</h2></div></div>`
        +(st.length?`<div class="stats5">${st.map(([v,l])=>`<div><b>${esc(v)}</b><span>${l}</span></div>`).join("")}</div>`:"");
      art.prepend(hd);
      shadow.querySelector("#raBack").addEventListener("click",top_);
      const tf=shadow.querySelector("#tfuri");
      const tn=shadow.querySelector("#ten");
      // default_lang 付きは、あ＝日本語本文／EN＝英語本文の言語切り替え（公開ページと同期）。
      // 英会話回は日本語デフォルト、日本語初心者回は英語デフォルト。無ければ従来どおり
      // あ＝ふりがな／EN＝英語訳を全部開く。
      const def=(DATA.default_lang==="en"||DATA.default_lang==="ja")?DATA.default_lang:null;
      const dets=[...shadow.querySelectorAll("details.en")].filter(d=>d.closest(".ch")&&d.closest(".ch").querySelector(".story"));
      const ja=dets.filter(d=>{const s=d.querySelector("summary");return s&&s.textContent.includes("日本語");});
      if(def&&dets.length){
        let mode=ja.length?"en":"ja";
        tf.title="日本語";tf.setAttribute("aria-label","日本語");tn.title="English";tn.setAttribute("aria-label","English");
        const set=()=>{tf.setAttribute("aria-pressed",mode==="ja");tn.setAttribute("aria-pressed",mode==="en");};
        const swap=()=>{dets.forEach(d=>{const ch=d.closest(".ch"),st=ch&&ch.querySelector(".story");if(!st)return;
          const sum=d.querySelector("summary");
          const trans=[...d.childNodes].filter(n=>n!==sum).map(n=>n.nodeType===3?n.textContent:n.outerHTML).join("");
          const main=st.innerHTML;st.innerHTML=trans;
          d.innerHTML=`<summary>${mode==="ja"?"English":"日本語"}</summary>`+main;d.open=false;});};
        tf.addEventListener("click",()=>{hideHint();if(mode==="ja")return;mode="ja";swap();set();});
        tn.addEventListener("click",()=>{hideHint();if(mode==="en")return;mode="en";swap();set();});
        if(mode!==def){mode=def;swap();}
        set();
        // 初回だけ右上ボタンから吹き出しで言語切り替えを案内（案1・公開ページと同期）
        let hint=null;
        function hideHint(){if(hint){hint.classList.remove("show");const h=hint;hint=null;setTimeout(()=>h.remove(),400);}}
        try{
          if(!localStorage.getItem("rn:langhint")){
            localStorage.setItem("rn:langhint","1");
            const bar=tf.closest(".lbar"),tg=tf.closest(".tg2");
            if(bar&&tg){hint=document.createElement("div");hint.className="langhint";
              hint.innerHTML=def==="en"?"Tap here to switch to Japanese<small>あ をタップすると日本語に切り替えられます</small>":"ここをタップすると英語に切り替えられます<small>Tap EN for English</small>";
              bar.appendChild(hint);tg.classList.add("pulse");
              requestAnimationFrame(()=>requestAnimationFrame(()=>hint&&hint.classList.add("show")));
              setTimeout(hideHint,4200);}
          }
        }catch(e){}
      }else{
        tf.addEventListener("click",()=>{const on=shadow.querySelector(".page").classList.toggle("nofuri");tf.setAttribute("aria-pressed",!on);});
        tn.addEventListener("click",()=>{const open=tn.getAttribute("aria-pressed")!=="true";
          shadow.querySelectorAll("details.en").forEach(d=>d.open=open);tn.setAttribute("aria-pressed",open);});
      }
      async function audioUrl(n){
        const k=id+"-"+n;
        if(!audioCache[k]){
          const r=await fetch("/api/notebook-audio",{method:"POST",headers:{"Content-Type":"application/json","X-Jugyo":"1"},
            body:JSON.stringify({name,master:saved(),id,n})});
          if(!r.ok)throw new Error("audio HTTP "+r.status);
          audioCache[k]=URL.createObjectURL(await r.blob());
        }
        return audioCache[k];
      }
      async function play(n,isChain){
        stopAudio();chain=!!isChain;
        const a=new Audio(await audioUrl(n));curAudio=a;
        const btn=shadow.querySelector(`.play[data-i="${n}"]`);if(btn)btn.classList.add("on");
        const ch=shadow.querySelector("#ch"+n);if(ch)ch.classList.add("reading");
        const pa=shadow.querySelector("#pall");if(chain&&pa)pa.classList.add("on");
        a.onended=()=>{if(chain&&L.audio.includes(n+1)){play(n+1,true);
          const nx=shadow.querySelector("#ch"+(n+1));if(nx)nx.scrollIntoView({behavior:"smooth",block:"center"});}
          else stopAudio();};
        a.play();
      }
      shadow.querySelectorAll(".play").forEach(b=>b.addEventListener("click",()=>{
        const n=+b.dataset.i;if(b.classList.contains("on")){stopAudio();return;}play(n,false);}));
      const pa=shadow.querySelector("#pall");
      if(pa)pa.addEventListener("click",()=>{if(pa.classList.contains("on")){stopAudio();return;}play(L.audio[0]||1,true);});
    }
    load();
  }
};
})();
