/* 復習ノート本体（合言葉つき暗号化ページ）を、じゅぎょうログ「復習ノート」タブの中でそのまま読む（案1）。
   対応表 window.REVIEW_ARCHIVE は mini 実名版だけに注入される（build_site.py が
   ~/jugyo-log/data/review-archive.json から生成）。公開版には対応表が無いので何も出ない。
   マスター合言葉はこの端末の localStorage にだけ保存し、生徒ページへ ?master= で渡して自動解錠する。
   生徒側の合言葉必須はそのまま（このファイルは先生側の入口だけ）。 */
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
.ra-frame{display:block;width:100%;height:min(78dvh,900px);border:2px solid var(--line);border-radius:14px;background:#fffdf4}
.ra-form{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}
.ra-form input{flex:1 1 220px;min-width:0;border:2px solid var(--line);border-radius:12px;padding:10px 12px;font:700 14px ui-monospace,SFMono-Regular,monospace;color:var(--navy);background:#fffdf4}
.ra-form button{border:0;border-radius:999px;padding:10px 18px;font-weight:900;font-size:14px;background:var(--blue);color:#fff;box-shadow:0 3px 0 var(--navy)}
.ra-note{font-size:12.5px;color:var(--mut);font-weight:700;margin-top:8px}
.ra-forget{background:none;border:0;color:var(--mut);text-decoration:underline;font:inherit;font-size:12px;cursor:pointer;padding:0}
@media(max-width:820px){.ra-frame{height:72dvh}.ra-box{padding:10px}}
`;
const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);
const urlOf=a=>"https://yukitchy.github.io/booking-trends-board/notes/"+a.token+"/";
const saved=()=>{try{return localStorage.getItem(LS)||""}catch(e){return""}};
window.RA={
  has:name=>!!ARCH[name],
  info:name=>ARCH[name]||null,
  mount(el,name){
    const a=ARCH[name];if(!a||!el)return;
    const render=()=>{
      const mp=saved();
      el.innerHTML=`<div class="ra-box">
<div class="ra-head"><b>復習ノート本体</b><span class="ra-pill${mp?"":" wait"}">${mp?"マスター解錠済み":"マスター合言葉が未入力"}</span>
<a class="ra-open" href="${urlOf(a)}" target="_blank" rel="noopener">別タブで開く ↗</a></div>
${mp?"":`<form class="ra-form" id="raForm"><input id="raPw" type="password" autocomplete="current-password" autocapitalize="none" autocorrect="off" spellcheck="false" placeholder="マスター合言葉を一度だけ入れる" aria-label="マスター合言葉"><button type="submit">解錠して読む</button></form>`}
<iframe class="ra-frame" title="${esc(name)}の復習ノート" src="${urlOf(a)}${mp?"?master="+encodeURIComponent(mp):""}" loading="lazy"></iframe>
<div class="ra-note">生徒ページと同じ中身をこの画面の中で表示している。${mp?`マスター合言葉はこの端末に保存済みで、どの生徒のノートも入力なしで開く。<button type="button" class="ra-forget" id="raForget">この端末から消す</button>`:"一度入れれば、この端末ではどの生徒のノートも入力なしで開く。"}</div>
</div>`;
      const f=el.querySelector("#raForm");
      if(f)f.addEventListener("submit",ev=>{ev.preventDefault();
        const v=el.querySelector("#raPw").value.trim();if(!v)return;
        try{localStorage.setItem(LS,v)}catch(e){}
        render();});
      const fg=el.querySelector("#raForget");
      if(fg)fg.addEventListener("click",()=>{try{localStorage.removeItem(LS)}catch(e){}render();});
    };
    render();
  }
};
})();
