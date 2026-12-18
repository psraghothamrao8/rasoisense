{
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const AN=window.Android;
const speak=s=>{try{if(AN&&AN.speak){AN.speak(s);return}const u=new SpeechSynthesisUtterance(s);u.lang='en-IN';speechSynthesis.cancel();speechSynthesis.speak(u)}catch(e){}};
const buzz=ms=>{try{if(AN&&AN.vibrate)AN.vibrate(ms);else navigator.vibrate&&navigator.vibrate(ms)}catch(e){}};
const awake=on=>{try{AN&&AN.keepAwake&&AN.keepAwake(on)}catch(e){}};
let n=0,events=[],ctx=null,src=null,proc=null,stream=null,det=null,hissOn=false,started=0;
const clock=()=>new Date().toLocaleTimeString([],{hour:'numeric',minute:'2-digit'});
function render(){
  const tg=+$('target').value;$('count').textContent=n;
  $('dots').innerHTML=Array.from({length:tg},(_,i)=>`<i class="${i<n?'on':''}"></i>`).join('');
  $('events').innerHTML=events.length?events.slice().reverse().map(e=>`<li>${esc(e)}</li>`).join(''):'<li class="m">Nothing yet.</li>';
}
function alertBox(cls,txt){const a=$('alert');a.className=txt?'alert show '+cls:'alert';a.textContent=txt||''}
function onEvent(e){
  const tg=+$('target').value;
  if(e.type==='whistle'){n++;events.push(`Whistle ${n} at ${clock()}`);buzz(200);
    if(n===tg){alertBox('red',`Whistle ${n}! Switch off the stove.`);speak(`That was whistle ${n}. Switch off the stove now.`);buzz(800)}
    else if(n<tg){speak(`Whistle ${n}.`)}}
  if(e.type==='hiss'){hissOn=true;events.push(`Gas hiss at ${clock()}`);alertBox('red','I hear gas hissing. Check the stove knob.');speak('I hear gas hissing. Please check the stove knob.');buzz(1200)}
  if(e.type==='hiss-end'&&hissOn){hissOn=false;if(n<tg)alertBox('','')}
  render();
}
// scrolling sound picture
const cv=$('cv');let cc=null,col=0;
function setupCanvas(){const dp=devicePixelRatio||1;cv.width=cv.clientWidth*dp;cv.height=cv.clientHeight*dp;cc=cv.getContext('2d');cc.fillStyle='#05091A';cc.fillRect(0,0,cv.width,cv.height);col=0}
let lref=null;
function onFrame(mag,t,isW,isH){
  if(!cc)setupCanvas();const H=cv.height,W=cv.width,bands=40;
  if(col>=W){const img=cc.getImageData(2,0,W-2,H);cc.putImageData(img,0,0);col=W-2}
  cc.fillStyle='#05091A';cc.fillRect(col,0,2,H);
  const L=[];for(let b=0;b<bands;b++){const k0=Math.floor(Math.pow(mag.length,b/bands)),k1=Math.max(k0+1,Math.floor(Math.pow(mag.length,(b+1)/bands)));let s=0;for(let k=k0;k<k1;k++)s+=mag[k];L.push(Math.log10(s/(k1-k0)+1e-10))}
  const med=L.slice().sort((a,b)=>a-b)[bands>>1];lref=lref===null?med:lref*0.98+med*0.02;
  for(let b=0;b<bands;b++){const v=Math.max(0.04,Math.min(1,(L[b]-lref+0.5)/4.5));cc.fillStyle=isW?`rgba(92,242,195,${v})`:isH?`rgba(255,93,93,${v})`:`rgba(120,150,255,${v*0.8})`;cc.fillRect(col,H-(b+1)*H/bands,2,H/bands+1)}
  col+=2;
}
async function start(){
  try{stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false}})}
  catch(e){$('state').textContent='The microphone is off for this app. Allow it in settings, or try the sample kitchen.';return}
  ctx=new (window.AudioContext||window.webkitAudioContext)();src=ctx.createMediaStreamSource(stream);
  det=new LiveDetector(ctx.sampleRate,onEvent,onFrame);proc=ctx.createScriptProcessor(4096,1,1);
  proc.onaudioprocess=ev=>det.push(new Float32Array(ev.inputBuffer.getChannelData(0)));
  const mute=ctx.createGain();mute.gain.value=0;src.connect(proc);proc.connect(mute);mute.connect(ctx.destination);
  started=Date.now();awake(true);$('go').textContent='Stop listening';$('go').className='stop';$('state').textContent='Listening. Keep cooking.';speak('Listening.');
}
function stop(){try{proc&&proc.disconnect();src&&src.disconnect();stream&&stream.getTracks().forEach(t=>t.stop());ctx&&ctx.close()}catch(e){}
  ctx=src=proc=stream=null;awake(false);$('go').textContent='Start listening';$('go').className='pri';$('state').textContent='Stopped.'}
$('go').onclick=()=>ctx?stop():start();
$('reset').onclick=()=>{n=0;events=[];hissOn=false;alertBox('','');render()};
$('target').onchange=render;
// sample kitchen: the same detector fed with a made-up recording, played aloud
function makeSample(sr){const T=40,len=T*sr,x=new Float32Array(len);let s=1;const r=()=>{s=(s*16807)%2147483647;return s/2147483647},g=()=>{let u=0;for(let i=0;i<6;i++)u+=r();return u-3};
  let b=0,m=0;for(let i=0;i<len;i++){b+=g();m=m*0.9995+b*0.0005;x[i]=(b-m)*0.004}
  for(let k=0;k<300;k++){const i=Math.floor(r()*(len-2000)),f=200+r()*400;for(let j=0;j<Math.round(0.03*sr);j++)x[i+j]+=0.04*Math.sin(2*Math.PI*f*j/sr)*Math.exp(-j/(0.008*sr))}
  for(const st of [6,15,25]){const i0=st*sr,d=2,L=d*sr;let ph=0;for(let j=0;j<L;j++){const t=j/sr,env=Math.min(1,t/0.15)*Math.min(1,(d-t)/0.3),f=3200+60*Math.sin(2*Math.PI*5*t);ph+=2*Math.PI*f/sr;x[i0+j]+=(0.5*Math.sin(ph)+0.15*Math.sin(2*ph)+0.03*g())*env}}
  for(let i=30*sr;i<38*sr;i++)x[i]+=0.1*g();let mx=0;for(const v of x)mx=Math.max(mx,Math.abs(v));for(let i=0;i<len;i++)x[i]*=0.9/mx;return x}
$('sample').onclick=()=>{if(ctx)stop();ctx=new (window.AudioContext||window.webkitAudioContext)();const sr=ctx.sampleRate,x=makeSample(sr);
  const buf=ctx.createBuffer(1,x.length,sr);buf.getChannelData(0).set(x);src=ctx.createBufferSource();src.buffer=buf;
  det=new LiveDetector(sr,onEvent,onFrame);proc=ctx.createScriptProcessor(4096,1,1);proc.onaudioprocess=ev=>det.push(new Float32Array(ev.inputBuffer.getChannelData(0)));
  src.connect(proc);const mute=ctx.createGain();mute.gain.value=0;proc.connect(mute);mute.connect(ctx.destination);src.connect(ctx.destination);
  src.onended=()=>stop();src.start();$('go').textContent='Stop';$('go').className='stop';$('state').textContent='Playing a made-up kitchen with three whistles and a gas hiss.'};
// memory of what went in
const ING=['Salt','Haldi','Chilli','Oil','Ginger','Water'];let log=[];
try{log=JSON.parse(localStorage.getItem('rs_log')||'[]')}catch(e){}
const save=()=>{try{localStorage.setItem('rs_log',JSON.stringify(log))}catch(e){}};
const tm=ms=>new Date(ms).toLocaleTimeString([],{hour:'numeric',minute:'2-digit'});
const ago=ms=>{const m=Math.round((Date.now()-ms)/60000);return m<1?'just now':m===1?'1 minute ago':m<60?m+' minutes ago':Math.round(m/60)+' hours ago'};
function renderLog(){$('log').innerHTML=log.length?log.slice().reverse().map(e=>`<li>${esc(e.i)} <span class="m">at ${tm(e.t)}</span></li>`).join(''):'<li class="m">Tap an item when it goes in.</li>'}
$('ing').innerHTML=ING.map(i=>`<button data-i="${i}">+ ${i}</button>`).join('');
$('ing').onclick=e=>{const i=e.target.dataset&&e.target.dataset.i;if(!i)return;log.push({i,t:Date.now()});save();renderLog();buzz(60)};
const ALIAS={salt:'Salt',namak:'Salt',haldi:'Haldi',turmeric:'Haldi',chilli:'Chilli',chili:'Chilli',mirch:'Chilli',oil:'Oil',tel:'Oil',ginger:'Ginger',adrak:'Ginger',water:'Water',paani:'Water',pani:'Water'};
function answer(q){const s=q.toLowerCase();if(/whistle|seeti|siti/.test(s))return n?`${n} whistle${n>1?'s':''} so far.`:'No whistles yet.';
  const k=Object.keys(ALIAS).find(a=>s.includes(a));if(!k)return 'Ask about whistles or what went in, like "Did I add salt?"';
  const it=ALIAS[k],es=log.filter(e=>e.i===it);if(!es.length)return `No, ${it.toLowerCase()} hasn't gone in yet.`;
  const l=es[es.length-1];return `Yes, ${it.toLowerCase()} went in ${es.length>1?es.length+' times, last ':''}at ${tm(l.t)}, ${ago(l.t)}.`}
const ask=q=>{if(q.trim()){const a=answer(q);$('ans').textContent=a;speak(a)}};
$('ask').onclick=()=>ask($('q').value);$('q').onkeydown=e=>{if(e.key==='Enter')ask($('q').value)};
$('chips').innerHTML=['Did I add salt?','Haldi daala?','Kitni seeti hui?'].map(q=>`<button>${q}</button>`).join('');
$('chips').onclick=e=>{if(e.target.tagName==='BUTTON'){$('q').value=e.target.textContent;ask(e.target.textContent)}};
render();renderLog();
}
