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
if (typeof module !== 'undefined') module.exports = { analyse };
