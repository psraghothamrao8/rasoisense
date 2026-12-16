// RasoiSense on-device sound detector (shared by page and tests)
function fft(re, im) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const a = -2 * Math.PI / len, wr = Math.cos(a), wi = Math.sin(a);
    for (let i = 0; i < n; i += len) {
      let cr = 1, ci = 0;
      for (let k = 0; k < len / 2; k++) {
        const ur = re[i + k], ui = im[i + k];
        const vr = re[i + k + len / 2] * cr - im[i + k + len / 2] * ci;
        const vi = re[i + k + len / 2] * ci + im[i + k + len / 2] * cr;
        re[i + k] = ur + vr; im[i + k] = ui + vi;
        re[i + k + len / 2] = ur - vr; im[i + k + len / 2] = ui - vi;
        const t = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = t;
      }
    }
  }
}
function analyse(x, sr) {
  const N = 2048, hop = 1024, nf = Math.max(0, Math.floor((x.length - N) / hop) + 1);
  const win = new Float32Array(N).map((_, i) => 0.5 - 0.5 * Math.cos(2 * Math.PI * i / N));
  const binHz = sr / N, b0 = Math.round(1500 / binHz), b1 = Math.round(6000 / binHz), bh = Math.round(9000 / binHz);
  const bands = 48, spec = [], feat = [];
  const re = new Float32Array(N), im = new Float32Array(N);
  for (let f = 0; f < nf; f++) {
    for (let i = 0; i < N; i++) { re[i] = x[f * hop + i] * win[i]; im[i] = 0; }
    fft(re, im);
    const mag = new Float32Array(N / 2);
    let tot = 1e-12, band = 1e-12, pk = 0, lsum = 0, cnt = 0, hb = 1e-12;
    for (let k = 1; k < N / 2; k++) {
      const m = re[k] * re[k] + im[k] * im[k]; mag[k] = m; tot += m;
      if (k >= b0 && k <= b1) { band += m; if (m > pk) pk = m; }
      if (k >= 40 && k <= bh) { lsum += Math.log(m + 1e-12); cnt++; hb += m; }
    }
    const flat = Math.exp(lsum / cnt) / (hb / cnt);
    feat.push({ e: tot, ratio: band / tot, peak: pk / (band / (b1 - b0 + 1)), flat });
    const row = new Float32Array(bands);
    for (let b = 0; b < bands; b++) {
      const k0 = Math.floor(Math.pow(N / 2, b / bands)), k1 = Math.max(k0 + 1, Math.floor(Math.pow(N / 2, (b + 1) / bands)));
      let s = 0; for (let k = k0; k < k1; k++) s += mag[k]; row[b] = Math.log10(s / (k1 - k0) + 1e-10);
    }
    spec.push(row);
  }
  const es = feat.map(f => f.e).sort((a, b) => a - b), floor = es[Math.floor(es.length * 0.2)] || 1e-9;
  const dt = hop / sr;
  const runs = (test, minLen, gap) => {
    const out = []; let s = -1, last = -1;
    feat.forEach((f, i) => {
      if (test(f)) { if (s < 0 || i - last > gap / dt) { if (s >= 0) out.push([s, last]); s = i; } last = i; }
    });
    if (s >= 0) out.push([s, last]);
    return out.filter(([a, b]) => (b - a + 1) * dt >= minLen).map(([a, b]) => ({ t0: a * dt, t1: (b + 1) * dt + N / sr }));
  };
  const whistles = runs(f => f.ratio > 0.5 && f.peak > 10 && f.e > floor * 8, 0.45, 0.3);
  const inW = t => whistles.some(w => t >= w.t0 - 0.3 && t <= w.t1 + 0.3);
  const hiss = runs(f => f.flat > 0.35 && f.e > floor * 4, 3, 0.5).filter(h => !inW((h.t0 + h.t1) / 2));
  return { whistles, hiss, spec, dt, duration: x.length / sr };
}
if (typeof module !== "undefined") module.exports = { analyse };

// Streaming version for live microphone input. Feed any chunk size; calls onEvent({type, t0, t1}).
class LiveDetector {
  constructor(sr, onEvent, onFrame) {
    this.sr = sr; this.on = onEvent; this.onFrame = onFrame || (() => {});
    this.N = 2048; this.hop = 1024; this.buf = new Float32Array(0); this.f = 0;
    this.win = new Float32Array(this.N).map((_, i) => 0.5 - 0.5 * Math.cos(2 * Math.PI * i / this.N));
    const binHz = sr / this.N; this.b0 = Math.round(1500 / binHz); this.b1 = Math.round(6000 / binHz); this.bh = Math.round(9000 / binHz);
    this.hist = []; this.floor = 1e-9; this.w = null; this.h = null; this.dt = this.hop / sr;
    this.re = new Float32Array(this.N); this.im = new Float32Array(this.N);
  }
  push(chunk) {
    const b = new Float32Array(this.buf.length + chunk.length); b.set(this.buf); b.set(chunk, this.buf.length); this.buf = b;
    while (this.buf.length >= this.N) { this.frame(this.buf.subarray(0, this.N)); this.buf = this.buf.slice(this.hop); }
  }
  frame(x) {
    const { N, re, im } = this; for (let i = 0; i < N; i++) { re[i] = x[i] * this.win[i]; im[i] = 0; }
    fft(re, im);
    let tot = 1e-12, band = 1e-12, pk = 0, lsum = 0, cnt = 0, hb = 1e-12; const mag = new Float32Array(N / 2);
    for (let k = 1; k < N / 2; k++) {
      const m = re[k] * re[k] + im[k] * im[k]; mag[k] = m; tot += m;
      if (k >= this.b0 && k <= this.b1) { band += m; if (m > pk) pk = m; }
      if (k >= 40 && k <= this.bh) { lsum += Math.log(m + 1e-12); cnt++; hb += m; }
    }
    const t = this.f * this.dt; this.f++;
    this.hist.push(tot); if (this.hist.length > 400) this.hist.shift();
    if (this.f % 20 === 1) { const s = this.hist.slice().sort((a, b) => a - b); this.floor = s[Math.floor(s.length * 0.2)] || 1e-9; }
    const ratio = band / tot, peak = pk / (band / (this.b1 - this.b0 + 1)), flat = Math.exp(lsum / cnt) / (hb / cnt);
    const isW = this.f > 20 && ratio > 0.5 && peak > 10 && tot > this.floor * 8;
    const isH = this.f > 20 && flat > 0.35 && tot > this.floor * 4 && !this.w;
    this.onFrame(mag, t, isW, isH);
    this.w = this.run(this.w, isW, t, 0.3, w => { if (w.t1 - w.t0 >= 0.45) this.on({ type: 'whistle', t0: w.t0, t1: w.t1 }); });
    this.h = this.run(this.h, isH, t, 0.5, h => { if (h.fired) this.on({ type: 'hiss-end', t0: h.t0, t1: h.t1 }); });
    if (this.h && !this.h.fired && this.h.t1 - this.h.t0 >= 3) { this.h.fired = true; this.on({ type: 'hiss', t0: this.h.t0, t1: this.h.t1 }); }
  }
  run(r, hit, t, gap, end) {
    if (hit) { if (!r) r = { t0: t, t1: t + this.dt }; else r.t1 = t + this.dt; return r; }
    if (r && t - r.t1 > gap) { end(r); return null; }
    return r;
  }
}
if (typeof module !== 'undefined') module.exports.LiveDetector = LiveDetector;
