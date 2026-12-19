// Reproducible design-only browser rasterization. Node built-ins; no downloaded packages.
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {spawn} from 'node:child_process';
import {pathToFileURL} from 'node:url';
const root=process.cwd();
const report=path.join(root,'docs/reports/phase_00b_01');
const browser=process.env.KINETIC_BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const mode=process.argv[2] || 'assets';
const profile=await fs.mkdtemp(path.join(os.tmpdir(),'kinetic-00b01-browser-'));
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
  const evaluate=async expression=>{const value=await page('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(value.exceptionDetails)throw new Error(JSON.stringify(value.exceptionDetails));return value.result.value;};
  async function capture(url,w,h,destination){
    await page('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile:false});
    await page('Page.navigate',{url});
    for(let n=0;n<60;n++){
      const ready=await evaluate("document.readyState==='complete' && [...document.images].every(i=>i.complete && i.naturalWidth>0)");
      if(ready)break;if(n===59)throw new Error(`Page did not load: ${url}`);await new Promise(r=>setTimeout(r,50));
    }
    await evaluate("document.fonts.ready.then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))");
    const metrics=await evaluate(`({viewport:[innerWidth,innerHeight],page:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],black:getComputedStyle(document.body).backgroundColor,images:[...document.images].map(i=>({src:i.getAttribute('src'),natural:[i.naturalWidth,i.naturalHeight]})),overflows:[...document.querySelectorAll('[data-check]')].filter(e=>e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1).map(e=>({text:e.textContent.trim(),client:[e.clientWidth,e.clientHeight],scroll:[e.scrollWidth,e.scrollHeight]}))})`);
    const {data}=await page('Page.captureScreenshot',{format:'png',captureBeyondViewport:false,clip:{x:0,y:0,width:w,height:h,scale:1}});
    await fs.mkdir(path.dirname(path.join(root,destination)),{recursive:true});
    await fs.writeFile(path.join(root,destination),Buffer.from(data,'base64'));
    output.results.push({destination,width:w,height:h,metrics});
  }
  if(mode==='assets'){
    for(const [source,w,h,dest] of [
      ['brand/kinetic_music_mark.svg',512,512,'kinetic_music_mark_512.png'],
      ['brand/kinetic_music_mark.svg',48,48,'kinetic_music_mark_48.png'],
      ['brand/kinetic_music_mark.svg',24,24,'kinetic_music_mark_24.png'],
      ['home/home_templates.svg',1024,640,'home_templates_render.png'],
      ['onboarding/onboard_hear_motion.svg',1080,1270,'onboard_hear_motion_render.png']]){
      const svg=await fs.readFile(path.join(root,'design/source',source),'utf8');
      const html=`<html><head><style>html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#000000}svg{width:100%;height:100%;display:block}</style></head><body>${svg}</body></html>`;
      await capture('data:text/html;charset=utf-8,'+encodeURIComponent(html),w,h,'design/export/previews/'+dest);
    }
  } else if(mode==='previews'){
    const url=pathToFileURL(path.join(root,'design/inventory/PREVIEW_LAYOUTS.html')).href;
    for(const width of [360,393])for(const view of ['home','onboarding'])for(const scale of [1,1.3]){
      await capture(`${url}?view=${view}&width=${width}&scale=${scale}`,width,width===360?800:852,`design/export/previews/${view}_${width}_font_${scale===1?'100':'130'}.png`);
    }
    await capture(url,1728,1720,'design/inventory/ASSET_PREVIEW_CONTACT_SHEET.png');
    output.webpDecode=await evaluate(`Promise.all(['../export/webp/home_templates.webp','../export/webp/home_templates_512.webp','../export/webp/onboard_hear_motion.webp'].map(async src=>{const i=new Image();i.src=src;await i.decode();const c=document.createElement('canvas');c.width=i.naturalWidth;c.height=i.naturalHeight;const ctx=c.getContext('2d');ctx.drawImage(i,0,0);return {src,width:c.width,height:c.height,pixel:[...ctx.getImageData(0,0,1,1).data]};}))`);
  } else {throw new Error('Use assets or previews');}
  await fs.writeFile(path.join(report,`BROWSER_${mode.toUpperCase()}_RESULTS.json`),JSON.stringify(output,null,2)+'\n');
  console.log(JSON.stringify(output,null,2));
  await call('Browser.close');
} finally {
  if(socket)socket.close();
  if(child.exitCode===null)child.kill();
}
