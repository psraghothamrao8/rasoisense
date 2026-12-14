{
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
let res=null,audio=null,url=null,raf=0,said=0;
function makeSample(){
  const sr=48000,T=40,n=T*sr,x=new Float32Array(n);let s=1,r=()=>{s=(s*16807)%2147483647;return s/2147483647};
  const g=()=>{let u=0;for(let i=0;i<6;i++)u+=r();return u-3};
  let b=0,m=0;for(let i=0;i<n;i++){b+=g();m=m*0.9995+b*0.0005;x[i]=(b-m)*0.004}
  for(let k=0;k<300;k++){const i=Math.floor(r()*(n-2000)),f=200+r()*400;for(let j=0;j<1440;j++)x[i+j]+=0.04*Math.sin(2*Math.PI*f*j/sr)*Math.exp(-j/384)}
  for(const st of [6,15,25]){const i0=st*sr,d=2,L=d*sr;let ph=0;for(let j=0;j<L;j++){const t=j/sr,env=Math.min(1,t/0.15)*Math.min(1,(d-t)/0.3),f=3200+60*Math.sin(2*Math.PI*5*t);ph+=2*Math.PI*f/sr;x[i0+j]+=(0.5*Math.sin(ph)+0.15*Math.sin(2*ph)+0.03*g())*env}}
  for(let i=30*sr;i<38*sr;i++)x[i]+=0.035*g();
  let mx=0;for(const v of x)mx=Math.max(mx,Math.abs(v));for(let i=0;i<n;i++)x[i]*=0.9/mx;
  return {x,sr};
}
function wav(x,sr){const b=new ArrayBuffer(44+x.length*2),d=new DataView(b),w=(o,s)=>{for(let i=0;i<s.length;i++)d.setUint8(o+i,s.charCodeAt(i))};
  w(0,'RIFF');d.setUint32(4,36+x.length*2,true);w(8,'WAVEfmt ');d.setUint32(16,16,true);d.setUint16(20,1,true);d.setUint16(22,1,true);d.setUint32(24,sr,true);d.setUint32(28,sr*2,true);d.setUint16(32,2,true);d.setUint16(34,16,true);w(36,'data');d.setUint32(40,x.length*2,true);
  for(let i=0;i<x.length;i++)d.setInt16(44+i*2,Math.max(-1,Math.min(1,x[i]))*32767,true);return new Blob([b],{type:'audio/wav'})}
function draw(now){
  const cv=$('cv'),W=cv.clientWidth,H=cv.clientHeight,dp=devicePixelRatio||1;cv.width=W*dp;cv.height=H*dp;const c=cv.getContext('2d');c.scale(dp,dp);
  c.fillStyle='#05091A';c.fillRect(0,0,W,H);if(!res){c.fillStyle='#AEB8D8';c.font='15px Inter';c.fillText('The sound timeline shows here',16,H/2);return}
  const sp=res.spec,nb=sp[0].length;let lo=1e9,hi=-1e9;for(const r of sp)for(const v of r){if(v<lo)lo=v;if(v>hi)hi=v}
  const cw=W/sp.length,bh=(H-30)/nb;
  sp.forEach((r,i)=>r.forEach((v,b)=>{const k=(v-lo)/(hi-lo+1e-9);c.fillStyle=`rgba(${80+150*k},${110+120*k},255,${k*k})`;c.fillRect(i*cw,H-30-(b+1)*bh,cw+1,bh+1)}));
  const X=t=>t/res.duration*W;
  for(const h of res.hiss){c.fillStyle='rgba(255,93,93,.28)';c.fillRect(X(h.t0),0,X(h.t1)-X(h.t0),H-30);c.fillStyle='#FF5D5D';c.fillRect(X(h.t0),H-26,X(h.t1)-X(h.t0),8)}
  res.whistles.forEach((w,i)=>{c.fillStyle='rgba(92,242,195,.22)';c.fillRect(X(w.t0),0,X(w.t1)-X(w.t0),H-30);c.fillStyle='#5CF2C3';c.fillRect(X(w.t0),H-26,Math.max(4,X(w.t1)-X(w.t0)),8);c.font='600 14px Inter';c.fillText(String(i+1),X(w.t0)+3,16)});
  if(now!=null){c.fillStyle='#FFE27A';c.fillRect(X(now)-1,0,3,H)}
}
function heard(t){return res?res.whistles.filter(w=>w.t1<=t).length:0}
function speak(s){try{const u=new SpeechSynthesisUtterance(s);u.lang='en-IN';speechSynthesis.cancel();speechSynthesis.speak(u)}catch(e){}}
function ui(t){
  const n=heard(t),tg=+$('target').value;$('count').textContent=n;
  $('dots').innerHTML=Array.from({length:tg},(_,i)=>`<i class="${i<n?'on':''}"></i>`).join('');
  const hissNow=res&&res.hiss.find(h=>t>=h.t0+3&&t<=h.t1+1);
  const a=$('alert');
  if(n>=tg){a.className='alert show';a.textContent=`Whistle ${tg}! Switch off the stove.`;if(said<1){said=1;speak(`Whistle ${tg}. Switch off the stove now.`)}}
  else if(hissNow){a.className='alert show';a.textContent='Gas hiss with no flame sound. Check the knob.';if(said<2){said=2;speak('I hear gas hissing. Please check the stove knob.')}}
  else{a.className='alert';}
  $('state').textContent=audio&&!audio.paused?'Listening…':(res?'Done listening':'Press "Play sample kitchen" to start');
  draw(t);
}
function list(){
  const ev=[...res.whistles.map((w,i)=>({t:w.t0,h:`<span class="w">Whistle ${i+1}</span> at ${fmt(w.t0)}`})),...res.hiss.map(h=>({t:h.t0,h:`<span class="h">Gas hiss for ${Math.round(h.t1-h.t0)} s</span> from ${fmt(h.t0)}`}))].sort((a,b)=>a.t-b.t);
  $('events').innerHTML=ev.length?ev.map(e=>`<li>${e.h}</li>`).join(''):'<li class="m">No whistle or hiss found in this recording.</li>';
}
function run(x,sr,blob,name){
  stop();res=analyse(x,sr);said=0;list();$('info').textContent=`${esc(name)} · ${fmt(res.duration)}`;
  if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(blob);audio=new Audio(url);
  audio.play().catch(()=>{$('state').textContent='Press play again to hear it'});
  const tick=()=>{ui(audio.currentTime);if(!audio.paused&&!audio.ended)raf=requestAnimationFrame(tick);else ui(audio.ended?res.duration:audio.currentTime)};raf=requestAnimationFrame(tick);
}
function stop(){if(audio){audio.pause()}cancelAnimationFrame(raf);try{speechSynthesis.cancel()}catch(e){}}
$('sample').onclick=()=>{const {x,sr}=makeSample();run(x,sr,wav(x,sr),'Sample kitchen')};
$('stop').onclick=()=>{stop();if(res)ui(audio?audio.currentTime:0)};
$('file').onchange=async e=>{const f=e.target.files[0];if(!f)return;$('info').textContent='Reading…';
  try{const ac=new (window.AudioContext||window.webkitAudioContext)();const buf=await ac.decodeAudioData(await f.arrayBuffer());
    const ch=buf.numberOfChannels,n=buf.length,x=new Float32Array(n);for(let c=0;c<ch;c++){const d=buf.getChannelData(c);for(let i=0;i<n;i++)x[i]+=d[i]/ch}
    run(x,buf.sampleRate,f,f.name)}catch(err){$('info').textContent='Could not read that file. Try an MP3, WAV or MP4.'}
  e.target.value=''};
$('target').onchange=()=>{said=0;ui(audio?audio.currentTime:0)};
// memory
const ING=['Salt','Turmeric','Chilli','Oil','Ginger','Water'];let log=[];
try{log=JSON.parse(localStorage.getItem('rs_log')||'[]')}catch(e){}
const save=()=>{try{localStorage.setItem('rs_log',JSON.stringify(log))}catch(e){}};
const ago=ms=>{const m=Math.round((Date.now()-ms)/60000);return m<1?'just now':m===1?'1 minute ago':m<60?m+' minutes ago':Math.round(m/60)+' h ago'};
const tm=ms=>new Date(ms).toLocaleTimeString([], {hour:'numeric',minute:'2-digit'});
function renderLog(){$('log').innerHTML=log.length?log.slice().reverse().map(e=>`<li>${esc(e.i)} <span class="m">at ${tm(e.t)}</span></li>`).join('')+'<li><button id="clr">Clear</button></li>':'<li class="m">Nothing added yet.</li>';const b=$('clr');if(b)b.onclick=()=>{log=[];save();renderLog()}}
$('ing').innerHTML=ING.map(i=>`<button data-i="${i}">+ ${i}</button>`).join('');
$('ing').onclick=e=>{const i=e.target.dataset&&e.target.dataset.i;if(!i)return;log.push({i,t:Date.now()});save();renderLog()};
function answer(q){
  const s=q.toLowerCase(),hit=ING.find(i=>s.includes(i.toLowerCase())||(i==='Turmeric'&&s.includes('haldi'))||(i==='Salt'&&s.includes('namak'))||(i==='Chilli'&&s.includes('mirch')));
  if(/whistle|seeti/.test(s)){const n=heard(audio?audio.currentTime:0);return n?`${n} whistle${n>1?'s':''} so far.`:'No whistles yet.'}
  if(!hit)return 'I can answer about whistles and what went in the pot. Try "Did I add salt?"';
  const es=log.filter(e=>e.i===hit);if(!es.length)return `No, I haven't seen ${hit.toLowerCase()} go in yet.`;
  const last=es[es.length-1];return `Yes, ${hit.toLowerCase()} went in ${es.length>1?es.length+' times, last ':''}at ${tm(last.t)} (${ago(last.t)}).`;
}
const doAsk=q=>{if(q.trim())$('ans').textContent=answer(q)};
$('ask').onclick=()=>doAsk($('q').value);$('q').onkeydown=e=>{if(e.key==='Enter')doAsk($('q').value)};
$('chips').innerHTML=['Did I add salt?','Haldi daala?','How many whistles?'].map(q=>`<button>${q}</button>`).join('');
$('chips').onclick=e=>{if(e.target.tagName==='BUTTON'){$('q').value=e.target.textContent;doAsk(e.target.textContent)}};
renderLog();ui(0);
new ResizeObserver(()=>draw(audio?audio.currentTime:null)).observe($('cv'));
}
