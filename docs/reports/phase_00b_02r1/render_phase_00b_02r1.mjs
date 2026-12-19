// Reproducible design-only browser rasterization. Node built-ins; no downloaded packages.
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {spawn} from 'node:child_process';
import {pathToFileURL} from 'node:url';
const root=process.cwd();
const report=path.join(root,'docs/reports/phase_00b_02r1');
const browser=process.env.KINETIC_BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const mode=process.argv[2] || 'assets';
const profile=await fs.mkdtemp(path.join(os.tmpdir(),'kinetic-00b02r1-browser-'));
const child=spawn(browser,['--headless=new','--disable-gpu','--disable-extensions','--no-first-run','--no-default-browser-check','--disable-background-networking','--allow-file-access-from-files','--remote-debugging-port=0',`--user-data-dir=${profile}`,'about:blank'],{windowsHide:true,stdio:['ignore','pipe','pipe']});
let stderr='';
let socket;
const output={mode,node:process.version,profile,browser,results:[]};
try {
  const endpoint=await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(new Error('Browser startup timeout')),20000);
    child.on('error',reject);
    child.stderr.on('data',chunk=>{stderr+=chunk;const m=stderr.match(/DevTools listening on (ws:\/\/[^\s]+)/);if(m){clearTimeout(timer);resolve(m[1]);}});
  });
  socket=new WebSocket(endpoint);
  await new Promise((resolve,reject)=>{socket.onopen=resolve;socket.onerror=reject;});
  let id=0;const pending=new Map();
  socket.onmessage=event=>{const result=JSON.parse(event.data);if(result.id){const task=pending.get(result.id);pending.delete(result.id);clearTimeout(task.timer);result.error?task.reject(new Error(JSON.stringify(result.error))):task.resolve(result.result);}};
  const call=(method,params={},sessionId)=>new Promise((resolve,reject)=>{const number=++id;const timer=setTimeout(()=>{pending.delete(number);reject(new Error(`CDP timeout ${method}`));},20000);pending.set(number,{resolve,reject,timer});socket.send(JSON.stringify({id:number,method,params,...(sessionId?{sessionId}:{})}));});
  output.version=await call('Browser.getVersion');
  const {targetId}=await call('Target.createTarget',{url:'about:blank'});
  const {sessionId}=await call('Target.attachToTarget',{targetId,flatten:true});
  const page=(method,params={})=>call(method,params,sessionId);
  await page('Page.enable');
  await page('Network.enable');
  await page('Network.setBlockedURLs',{urls:['http://*','https://*']});
  output.offlinePolicy='HTTP and HTTPS blocked; file review and embedded images only';
  const evaluate=async expression=>{const value=await page('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(value.exceptionDetails)throw new Error(JSON.stringify(value.exceptionDetails));return value.result.value;};
  async function capture(url,w,h,destination){
    await page('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile:false});
    await page('Page.navigate',{url});
    for(let n=0;n<60;n++){
      const ready=await evaluate("document.readyState==='complete' && [...document.images].every(i=>i.complete && i.naturalWidth>0)");
      if(ready)break;if(n===59)throw new Error(`Page did not load: ${url}`);await new Promise(r=>setTimeout(r,50));
    }
    await evaluate("document.fonts.ready.then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))");
    const metrics=await evaluate(`({viewport:[innerWidth,innerHeight],page:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],black:getComputedStyle(document.body).backgroundColor,images:[...document.images].map(i=>({src:i.getAttribute('src').startsWith('data:')?'embedded-data-uri':i.getAttribute('src'),natural:[i.naturalWidth,i.naturalHeight],rect:(()=>{const r=i.getBoundingClientRect();return {x:r.x,y:r.y,right:r.right,bottom:r.bottom,width:r.width,height:r.height}})()})),controls:[...document.querySelectorAll('[data-control]')].map(e=>{const r=e.getBoundingClientRect();return {text:e.textContent.trim(),width:r.width,height:r.height,x:r.x,y:r.y,bottom:r.bottom}}),textBounds:[...document.querySelectorAll('[data-check]')].map(e=>{const r=e.getBoundingClientRect();return {text:e.textContent.trim(),x:r.x,y:r.y,right:r.right,bottom:r.bottom}}),scrollers:[...document.querySelectorAll('.main')].map(e=>({client:e.clientHeight,scroll:e.scrollHeight,overflow:getComputedStyle(e).overflowY})),overflows:[...document.querySelectorAll('[data-check]')].filter(e=>e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1).map(e=>({text:e.textContent.trim(),client:[e.clientWidth,e.clientHeight],scroll:[e.scrollWidth,e.scrollHeight]}))})`);
    if(mode==='assets')await page('Emulation.setDefaultBackgroundColorOverride',{color:{r:0,g:0,b:0,a:0}});
    const {data}=await page('Page.captureScreenshot',{format:'png',captureBeyondViewport:false,clip:{x:0,y:0,width:w,height:h,scale:1}});
    await fs.mkdir(path.dirname(path.join(root,destination)),{recursive:true});
    await fs.writeFile(path.join(root,destination),Buffer.from(data,'base64'));
    // Contrast uses the actual composited background with only text paint suppressed.
    // This conservative rectangle sampling is browser-only, not native WCAG certification.
    if(mode==='previews' && /\/(home|hear|shape|share|templates|composer)_\d+_font_/.test(destination)){
      const text=await evaluate(`(()=>{const rows=[];for(const el of document.querySelectorAll('[data-check]')){const walk=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n;while(n=walk.nextNode()){if(!n.textContent.trim())continue;const r=document.createRange();r.selectNodeContents(n);const st=getComputedStyle(n.parentElement);for(const b of r.getClientRects())rows.push({text:n.textContent.trim(),color:st.color,fontSize:parseFloat(st.fontSize),weight:st.fontWeight,rect:{x:b.x,y:b.y,right:b.right,bottom:b.bottom}})}}return rows})()`);
      await evaluate(`(()=>{const st=document.createElement('style');st.id='qa-hide-text';st.textContent='[data-check],[data-check] *{color:transparent!important;text-shadow:none!important}';document.head.append(st)})()`);
      const bg=await page('Page.captureScreenshot',{format:'png',captureBeyondViewport:false,clip:{x:0,y:0,width:w,height:h,scale:1}});
      metrics.localContrast=await evaluate(`(async()=>{const im=new Image();im.src='data:image/png;base64,${bg.data}';await im.decode();const c=document.createElement('canvas');c.width=${w};c.height=${h};const ctx=c.getContext('2d');ctx.drawImage(im,0,0);const pixels=ctx.getImageData(0,0,c.width,c.height).data;const lum=rgb=>rgb.map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);return ${JSON.stringify(text)}.map(row=>{const fg=lum(row.color.match(/[\\d.]+/g).slice(0,3).map(Number));let min=99;const r=row.rect;for(let y=Math.max(0,Math.ceil(r.y));y<Math.min(c.height,Math.floor(r.bottom));y++)for(let x=Math.max(0,Math.ceil(r.x));x<Math.min(c.width,Math.floor(r.right));x++){const i=(y*c.width+x)*4;const b=lum([pixels[i],pixels[i+1],pixels[i+2]]);min=Math.min(min,(Math.max(fg,b)+.05)/(Math.min(fg,b)+.05))}return {...row,minimumRatio:+min.toFixed(3),threshold:row.fontSize>=24||(row.fontSize>=18.667&&Number(row.weight)>=700)?3:4.5}})})()`);
      await evaluate("document.querySelector('#qa-hide-text').remove()");
    }
    output.results.push({destination,width:w,height:h,metrics});
  }
  if(mode==='assets'){
    const map=JSON.parse(await fs.readFile(path.join(root,'docs/reports/phase_00b_02r1/SOURCE_MAP.json'),'utf8'));
    for(const {source,width:w,height:h} of map){
      const dest=path.basename(source,'.svg')+'_render.png';
      const svg=await fs.readFile(path.join(root,source),'utf8');
      const html=`<html><head><style>html,body{margin:0;width:100%;height:100%;overflow:hidden;background:transparent}svg{width:100%;height:100%;display:block}</style></head><body>${svg}</body></html>`;
      await capture('data:text/html;charset=utf-8,'+encodeURIComponent(html),w,h,'design/export/previews/phase_00b_02r1/'+dest);
    }
  } else if(mode==='previews'){
    const url=pathToFileURL(path.join(root,'design/inventory/PHASE_00B_02R1_PREMIUM_BACKGROUND_REVIEW.html')).href;
    for(const width of [360,393])for(const view of ['home','hear','shape','share'])for(const scale of [1,1.3]){
      await capture(`${url}?view=${view}&width=${width}&scale=${scale}`,width,width===360?800:852,`design/export/previews/phase_00b_02r1/${view}_${width}_font_${scale===1?'100':'130'}.png`);
    }
    for(const width of [360,393])for(const scale of [1,1.3]){
      await capture(`${url}?view=compare&width=${width}&scale=${scale}`,width*2+72,(width===360?800:852)+90,`design/export/previews/phase_00b_02r1/home_comparison_${width}_font_${scale===1?'100':'130'}.png`);
    }
    for(const view of ['home','hear','shape','share']){
      await capture(`${url}?view=${view}&width=393&scale=1&atmos=off`,393,852,`design/export/previews/phase_00b_02r1/${view}_393_atmos_off.png`);
    }
    await capture(`${url}?view=contact`,1440,1170,'design/inventory/PHASE_00B_02R1_CONTACT_SHEET.png');
    await page('Page.navigate',{url});
    await new Promise(r=>setTimeout(r,400));
    output.toggleCheck=await evaluate(`(()=>{const b=document.querySelector('#toggle');const before=[...document.querySelectorAll('.phone .atmos')].map(i=>getComputedStyle(i).display);b.click();const after=[...document.querySelectorAll('.phone .atmos')].map(i=>getComputedStyle(i).display);b.click();return {before,after,restored:b.textContent};})()`);
    const exportDir='design/export/webp/backgrounds/phase_00b_02r1';
    const register=(await fs.readdir(path.join(root,exportDir))).filter(n=>n.endsWith('.webp')).map(n=>({export:exportDir+'/'+n}));
    output.webpDecode=await evaluate(`Promise.all(${JSON.stringify(register.map(x=>pathToFileURL(path.join(root,x.export)).href))}.map(async src=>{const i=new Image();i.src=src;await i.decode();const c=document.createElement('canvas');c.width=i.naturalWidth;c.height=i.naturalHeight;const ctx=c.getContext('2d');ctx.drawImage(i,0,0);return {src,width:c.width,height:c.height,corner:[...ctx.getImageData(0,0,1,1).data]};}))`);
  } else {throw new Error('Use assets or previews');}
  await fs.writeFile(path.join(report,`BROWSER_${mode.toUpperCase()}_RESULTS.json`),JSON.stringify(output,null,2)+'\n');
  console.log(JSON.stringify({mode:output.mode,captures:output.results.length,browser:output.version.product}));
  await call('Browser.close');
} finally {
  if(socket)socket.close();
  if(child.exitCode===null)child.kill();
}
