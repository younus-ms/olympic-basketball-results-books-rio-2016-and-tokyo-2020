// Self-test + screenshots through the Chrome DevTools Protocol. No third-party packages.
import {spawn} from 'node:child_process';
import fs from 'node:fs';
const PORT=9333;
const chrome=spawn('google-chrome',['--headless=new','--disable-gpu','--no-sandbox','--hide-scrollbars',
  `--remote-debugging-port=${PORT}`,'--window-size=1280,1400','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function getWs(){
  for(let i=0;i<50;i++){
    try{const r=await fetch(`http://127.0.0.1:${PORT}/json/list`);const j=await r.json();
      const p=j.find(x=>x.type==='page');if(p)return p.webSocketDebuggerUrl;}catch(e){}
    await sleep(200);
  }
  throw new Error('no devtools');
}
const url=await getWs();
const ws=new WebSocket(url);
await new Promise(r=>ws.addEventListener('open',r));
let id=0;const pending=new Map();const errors=[];
ws.addEventListener('message',ev=>{
  const m=JSON.parse(ev.data);
  if(m.id&&pending.has(m.id)){pending.get(m.id)(m);pending.delete(m.id);}
  if(m.method==='Runtime.exceptionThrown')errors.push('EXC: '+(m.params.exceptionDetails.text||'')+' '+(m.params.exceptionDetails.exception&&m.params.exceptionDetails.exception.description||''));
  if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error')errors.push('CONSOLE: '+m.params.args.map(a=>a.value||a.description||'').join(' '));
  if(m.method==='Log.entryAdded'&&m.params.entry.level==='error')errors.push('LOG: '+m.params.entry.text);
});
const send=(method,params={})=>new Promise(r=>{const i=++id;pending.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});
const evalJs=async(expr)=>{const r=await send('Runtime.evaluate',{expression:expr,returnByValue:true,awaitPromise:true});
  if(r.result&&r.result.exceptionDetails)errors.push('EVAL: '+JSON.stringify(r.result.exceptionDetails.text));
  return r.result&&r.result.result?r.result.result.value:undefined;};
await send('Runtime.enable');await send('Log.enable');await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride',{width:1280,height:1400,deviceScaleFactor:1,mobile:false});
const outDir='/workspace/olybb/screenshots';fs.mkdirSync(outDir,{recursive:true});
async function shot(name){
  const h=await evalJs('Math.min(document.documentElement.scrollHeight,1900)');
  const r=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,
    clip:{x:0,y:0,width:1280,height:Math.max(600,h||1400),scale:1}});
  fs.writeFileSync(`${outDir}/${name}.png`,Buffer.from(r.result.data,'base64'));
}
const SCREENS=['overview','series','comparison','simulation','analyses','sources'];
const results={screens:{},analyses:{},controls:0,clicks:0,errors:[]};
for(const lang of ['ar','en']){
  await send('Page.navigate',{url:'about:blank'});await sleep(300);
  await send('Page.navigate',{url:'file:///workspace/olybb/index.html#overview&lang='+lang});
  await sleep(1500);
  await evalJs('ANF={sec:"all",q:""}');
  for(const s of SCREENS){
    await evalJs(`go('${s}')`);await sleep(350);
    const txt=await evalJs('document.querySelector("main").innerText.length');
    results.screens[lang+':'+s]=txt;
    await shot(`${s}-${lang}`);
  }
  // analyses count in both languages, and every section button
  await evalJs(`go('analyses')`);await sleep(300);
  const nAll=await evalJs('document.querySelectorAll("#an-list .an-card").length');
  const secs=await evalJs(`Array.from(document.querySelectorAll('#screen-analyses .tools button')).length`);
  for(let i=0;i<secs;i++){
    await evalJs(`document.querySelectorAll('#screen-analyses .tools button')[${i}].click()`);
    await sleep(60);results.clicks++;
  }
  const nSec=await evalJs('document.querySelectorAll("#an-list .an-card").length');
  results.analyses[lang]={all:nAll,afterSection:nSec,sections:secs};
  // open every <details> on every screen
  for(const s of SCREENS){
    await evalJs(`go('${s}')`);await sleep(200);
    const dn=await evalJs('document.querySelectorAll("details.expl").length');
    await evalJs('document.querySelectorAll("details.expl").forEach(d=>d.open=true)');
    results.screens[lang+':'+s+':details']=dn;
  }
  // exercise every select and number input
  for(const s of ['series','comparison','simulation']){
    await evalJs(`go('${s}')`);await sleep(250);
    const cnt=await evalJs('document.querySelectorAll("select").length');
    for(let i=0;i<cnt;i++){
      await evalJs(`(function(){const s=document.querySelectorAll("select")[${i}];const o=s.options;if(o.length>1){s.selectedIndex=1;s.dispatchEvent(new Event('change'));}})()`);
      await sleep(120);results.controls++;
    }
    const ncnt=await evalJs('document.querySelectorAll("input[type=number]").length');
    for(let i=0;i<ncnt;i++){
      await evalJs(`(function(){const s=document.querySelectorAll("input[type=number]")[${i}];s.value=String(Number(s.value)+3);s.dispatchEvent(new Event('change'));})()`);
      await sleep(120);results.controls++;
    }
  }
  // language toggle button
  await evalJs(`document.getElementById('${lang==='ar'?'btn-en':'btn-ar'}').click()`);await sleep(400);results.clicks++;
  await evalJs(`document.getElementById('${lang==='ar'?'btn-ar':'btn-en'}').click()`);await sleep(400);results.clicks++;
}
// offline check: no network requests other than the file itself
const netReq=await evalJs('performance.getEntriesByType("resource").map(r=>r.name).filter(n=>!n.startsWith("file:")).length');
results.networkRequests=netReq;
results.errors=errors;
fs.writeFileSync('/workspace/olybb/verify/selftest_results.json',JSON.stringify(results,null,1));
console.log(JSON.stringify({screens:results.screens,analyses:results.analyses,controls:results.controls,clicks:results.clicks,networkRequests:netReq,errors:errors.slice(0,10),errorCount:errors.length},null,1));
ws.close();chrome.kill();
