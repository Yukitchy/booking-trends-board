// 5案+ボードを PC/スマホで撮り、横はみ出し・画像切れを検査: node check.js（file://で読む）
const {chromium}=require(process.env.HOME+'/.dev-browser/node_modules/playwright-core');
const R=process.env.HOME+'/booking-trends-board/';
(async()=>{const b=await chromium.launch({channel:'chrome'});let bad=0;
for(const v of ['v1','v2','v3','v4','v5','board']){
 const u=v==='board'?R+'shingo-neta-designs/index.html':R+`shingo-neta-${v}/index.html`;
 for(const [w,h,t] of [[1280,1700,'pc'],[390,1500,'sp']]){
  const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:t==='sp'?2:1});
  await p.goto('file://'+u,{waitUntil:'networkidle'});await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}scrollTo(0,0)});await p.waitForTimeout(800);
  const r=await p.evaluate(()=>({ov:document.documentElement.scrollWidth-innerWidth,broken:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src),n:document.images.length}));
  const ng=r.ov>1||r.broken.length;if(ng)bad++;
  console.log(`${ng?'❌':'✅'} ${v} ${t} はみ出し${r.ov}px 画像${r.n}枚 切れ${r.broken.length}`,r.broken.join(' '));
  if(v!=='board')await p.screenshot({path:`/tmp/sn/${t}-${v}.png`});await p.close()}}
await b.close();process.exit(bad?1:0)})();
