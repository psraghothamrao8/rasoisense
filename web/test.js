const fs=require('fs');const {analyse}=require('./detect.js');
const b=fs.readFileSync(process.argv[2]);const n=(b.length-44)/2;const x=new Float32Array(n);
for(let i=0;i<n;i++)x[i]=b.readInt16LE(44+2*i)/32768;
const r=analyse(x,48000);console.log(JSON.stringify({w:r.whistles,h:r.hiss}));
