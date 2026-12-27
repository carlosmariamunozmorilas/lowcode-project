import {spawn} from 'node:child_process';import fs from 'node:fs';
const S=process.argv[2];const urls=JSON.parse(fs.readFileSync(S+'/ax/list.json'));
const c=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=9377','--user-data-dir='+S+'/axp','about:blank'],{stdio:'ignore'});
const z=ms=>new Promise(r=>setTimeout(r,ms));let T;for(let i=0;i<40&&!T;i++){await z(250);try{T=(await(await fetch('http://127.0.0.1:9377/json')).json()).find(x=>x.type=='page')}catch{}}
const ws=new WebSocket(T.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const w={};let load;
ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id)w[m.id](m.result??m);if(m.method=='Page.loadEventFired')load?.()};
const send=(method,params={})=>new Promise(r=>{w[++id]=r;ws.send(JSON.stringify({id,method,params}))});
await send('Page.enable');await send('Accessibility.enable');await send('Runtime.enable');
console.log((await send('Browser.getVersion')).product);
for(const width of [375,1366]){await send('Emulation.setDeviceMetricsOverride',{width,height:800,deviceScaleFactor:1,mobile:width<500});let tot={};
for(let i=0;i<urls.length;i++){const p=new Promise(r=>load=r);await send('Page.navigate',{url:'file:///'+S+'/ax/'+String(i).padStart(2,'0')+'.html'});await p;
const dom=(await send('Runtime.evaluate',{returnByValue:true,expression:`(()=>{const v=[...document.querySelectorAll('table')].filter(t=>t.getClientRects().length);return {tables:v.length,rows:v.reduce((a,t)=>a+t.rows.length,0),heads:v.reduce((a,t)=>a+t.querySelectorAll('th').length,0),cells:v.reduce((a,t)=>a+t.querySelectorAll('td').length,0),block:v.filter(t=>getComputedStyle(t).display=='block').length}})()`})).result.value;
const n=(await send('Accessibility.getFullAXTree')).nodes.filter(x=>!x.ignored);const k=r=>n.filter(x=>r.includes(x.role?.value)).length;
const ax={tables:k(['table']),rows:k(['row']),heads:k(['columnheader','rowheader']),cells:k(['cell','gridcell']),layout:k(['LayoutTable']),unnamed:n.filter(x=>x.role?.value=='table'&&!x.name?.value).length};
for(const o of [dom,ax])for(const q in o){const key=(o==dom?'dom.':'ax.')+q;tot[key]=(tot[key]||0)+o[q]}
if(['tables','rows','heads','cells'].some(q=>dom[q]!=ax[q])||ax.unnamed)console.log(width,urls[i],JSON.stringify(dom),JSON.stringify(ax));}
console.log(width,JSON.stringify(tot));}
await send('Browser.close');c.kill();process.exit();
