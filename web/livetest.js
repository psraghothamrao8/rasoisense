const fs=require('fs');const {LiveDetector}=require('./detect.js');
const b=fs.readFileSync(process.argv[2]);const n=(b.length-44)/2;const x=new Float32Array(n);
for(let i=0;i<n;i++)x[i]=b.readInt16LE(44+2*i)/32768;
const ev=[];const d=new LiveDetector(48000,e=>ev.push(e.type+'@'+e.t0.toFixed(1)));
for(let i=0;i<n;i+=4096)d.push(x.subarray(i,i+4096));console.log(ev.join(' '));
