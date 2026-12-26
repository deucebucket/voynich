//! Group-level Gibbs sampler.  A group is the set of tokens that must share one slot
//! (all tokens of one word type inside one context window).  Emissions are a collapsed
//! Dirichlet-multinomial over word types per slot (global), or switched off.
use crate::model::Theta;
use crate::rng::{lgamma, Rng};

pub struct Data<'a> {
    pub n: usize,
    pub v: usize,
    pub w: &'a [i32],
    pub ustart: &'a [u32],
    pub uend: Vec<u32>, // exclusive end of the token's unit
    pub bin: &'a [u8],
    pub g_off: Vec<u32>, // CSR: tokens of group g are g_tok[g_off[g]..g_off[g+1]]
    pub g_tok: Vec<u32>,
}

pub struct Hyper {
    pub alpha_a: f64,
    pub alpha_p: f64,
    pub beta: f64,
    pub learn_theta: bool,
    pub learn_mu: bool,
    pub emit: bool,
    pub sweeps: usize,
    pub burn: usize,
    pub anneal_t0: f64,
}

pub struct Out<'a> {
    pub z: &'a mut [i32],
    pub marg: &'a mut [f32],
    pub cent: &'a mut [f32],
    pub trace: &'a mut [f64],
}

fn resample_theta(d: &Data, z: &[u8], th: &mut Theta, h: &Hyper, rng: &mut Rng) {
    let k = th.k;
    let dmax = th.lam.len();
    let mut ca = vec![h.alpha_a; (k + 1) * k];
    let mut cp = vec![h.alpha_p; th.nbins * k];
    let (mut npos, mut nlag) = (1.0f64, 1.0f64);
    let mut r = vec![0.0f64; dmax + 2];
    for i in 0..d.n {
        let zi = z[i] as usize;
        let avail = i - d.ustart[i] as usize;
        let m = avail.min(dmax);
        r[0] = th.mu * th.pos[d.bin[i] as usize * k + zi];
        let mut tot = r[0];
        for dd in 1..=m {
            r[dd] = (1.0 - th.mu) * th.lam[dd - 1] * th.a[z[i - dd] as usize * k + zi];
            tot += r[dd];
        }
        r[m + 1] = if m < dmax { (1.0 - th.mu) * th.tail[m] * th.a[k * k + zi] } else { 0.0 };
        tot += r[m + 1];
        let mut u = rng.uniform() * tot;
        let mut c = 0;
        while c < m + 1 && u >= r[c] {
            u -= r[c];
            c += 1;
        }
        if c == 0 {
            cp[d.bin[i] as usize * k + zi] += 1.0;
            npos += 1.0;
        } else {
            let row = if c <= m { z[i - c] as usize } else { k };
            ca[row * k + zi] += 1.0;
            nlag += 1.0;
        }
    }
    for row in 0..=k {
        let (al, out) = (&ca[row * k..(row + 1) * k], &mut th.a[row * k..(row + 1) * k]);
        rng.dirichlet(al, out);
    }
    for b in 0..th.nbins {
        let (al, out) = (&cp[b * k..(b + 1) * k], &mut th.pos[b * k..(b + 1) * k]);
        rng.dirichlet(al, out);
    }
    if h.learn_mu {
        let x = rng.gamma(npos);
        let y = rng.gamma(nlag);
        th.mu = (x / (x + y)).clamp(1e-4, 1.0 - 1e-4);
    }
}

pub fn log_joint(d: &Data, z: &[u8], th: &Theta, h: &Hyper, cnt: &[f64], tot: &[f64]) -> f64 {
    let k = th.k;
    let mut ll = 0.0;
    for i in 0..d.n {
        ll += th.prob(i, z[i] as usize, z, d.ustart, d.bin).ln();
    }
    if h.emit {
        let vb = d.v as f64 * h.beta;
        for s in 0..k {
            ll += lgamma(vb) - lgamma(vb + tot[s]);
            for t in 0..d.v {
                let c = cnt[s * d.v + t];
                if c > 0.0 {
                    ll += lgamma(h.beta + c) - lgamma(h.beta);
                }
            }
        }
    }
    ll
}

pub fn run(d: &Data, th: &mut Theta, h: &Hyper, seed: u64, z_init: Option<&[i32]>, gprior: Option<&[f64]>, out: &mut Out) {
    let k = th.k;
    let ng = d.g_off.len() - 1;
    let mut rng = Rng::new(seed);
    let mut z = vec![0u8; d.n];
    for g in 0..ng {
        let toks = &d.g_tok[d.g_off[g] as usize..d.g_off[g + 1] as usize];
        let s = match z_init {
            Some(zi) => zi[toks[0] as usize] as u8,
            None => rng.below(k) as u8,
        };
        for &t in toks {
            z[t as usize] = s;
        }
    }
    let mut cnt = vec![0.0f64; k * d.v];
    let mut tot = vec![0.0f64; k];
    for i in 0..d.n {
        cnt[z[i] as usize * d.v + d.w[i] as usize] += 1.0;
        tot[z[i] as usize] += 1.0;
    }
    if h.learn_theta {
        resample_theta(d, &z, th, h, &mut rng);
    }
    let mut order: Vec<u32> = (0..ng as u32).collect();
    let mut stamp = vec![0u32; d.n];
    let mut tick = 0u32;
    let mut aff: Vec<u32> = Vec::new();
    let mut lp = vec![0.0f64; k];
    let mut margc = vec![0u32; d.n * k];
    let mut gent = vec![0.0f64; ng];
    let mut acc_a = vec![0.0f64; th.a.len()];
    let mut acc_p = vec![0.0f64; th.pos.len()];
    let mut acc_mu = 0.0;
    let mut nacc = 0usize;
    let dmax = th.lam.len();
    let vb = d.v as f64 * h.beta;
    for sweep in 0..h.sweeps {
        let temp = if sweep < h.burn && h.anneal_t0 > 1.0 {
            h.anneal_t0 + (1.0 - h.anneal_t0) * sweep as f64 / h.burn as f64
        } else {
            1.0
        };
        rng.shuffle(&mut order);
        for &g in order.iter() {
            let g = g as usize;
            let toks = &d.g_tok[d.g_off[g] as usize..d.g_off[g + 1] as usize];
            let nt = toks.len();
            let cur = z[toks[0] as usize] as usize;
            let wt = d.w[toks[0] as usize] as usize;
            cnt[cur * d.v + wt] -= nt as f64;
            tot[cur] -= nt as f64;
            tick += 1;
            aff.clear();
            for &t in toks {
                let t = t as usize;
                let end = (d.uend[t] as usize).min(t + dmax + 1);
                for j in t..end {
                    if stamp[j] != tick {
                        stamp[j] = tick;
                        aff.push(j as u32);
                    }
                }
            }
            let mut mx = f64::NEG_INFINITY;
            for s in 0..k {
                for &t in toks {
                    z[t as usize] = s as u8;
                }
                let mut l = 0.0;
                for &j in aff.iter() {
                    let j = j as usize;
                    l += th.prob(j, z[j] as usize, &z, d.ustart, d.bin).ln();
                }
                if h.emit {
                    let (c0, t0) = (cnt[s * d.v + wt] + h.beta, tot[s] + vb);
                    if nt <= 8 {
                        for j in 0..nt {
                            l += ((c0 + j as f64) / (t0 + j as f64)).ln();
                        }
                    } else {
                        l += lgamma(c0 + nt as f64) - lgamma(c0) - lgamma(t0 + nt as f64) + lgamma(t0);
                    }
                }
                if let Some(gp) = gprior {
                    l += gp[g * k + s];
                }
                lp[s] = l;
                if l > mx {
                    mx = l;
                }
            }
            // entropy of the T=1 conditional, then the (possibly tempered) draw
            let mut zt = 0.0;
            for s in 0..k {
                zt += (lp[s] - mx).exp();
            }
            if sweep >= h.burn {
                let mut e = 0.0;
                for s in 0..k {
                    let p = (lp[s] - mx).exp() / zt;
                    if p > 0.0 {
                        e -= p * p.ln();
                    }
                }
                gent[g] += e;
            }
            let mut zs = 0.0;
            for s in 0..k {
                lp[s] = ((lp[s] - mx) / temp).exp();
                zs += lp[s];
            }
            let mut u = rng.uniform() * zs;
            let mut pick = 0;
            while pick < k - 1 && u >= lp[pick] {
                u -= lp[pick];
                pick += 1;
            }
            for &t in toks {
                z[t as usize] = pick as u8;
            }
            cnt[pick * d.v + wt] += nt as f64;
            tot[pick] += nt as f64;
        }
        if h.learn_theta {
            resample_theta(d, &z, th, h, &mut rng);
        }
        out.trace[sweep] = log_joint(d, &z, th, h, &cnt, &tot);
        if sweep >= h.burn {
            for i in 0..d.n {
                margc[i * k + z[i] as usize] += 1;
            }
            for (a, b) in acc_a.iter_mut().zip(&th.a) {
                *a += b;
            }
            for (a, b) in acc_p.iter_mut().zip(&th.pos) {
                *a += b;
            }
            acc_mu += th.mu;
            nacc += 1;
        }
    }
    let nk = nacc.max(1) as f64;
    for i in 0..d.n {
        out.z[i] = z[i] as i32;
        for s in 0..k {
            out.marg[i * k + s] = (margc[i * k + s] as f64 / nk) as f32;
        }
    }
    for g in 0..ng {
        for &t in &d.g_tok[d.g_off[g] as usize..d.g_off[g + 1] as usize] {
            out.cent[t as usize] = (gent[g] / nk) as f32;
        }
    }
    if h.learn_theta && nacc > 0 {
        for (a, b) in th.a.iter_mut().zip(&acc_a) {
            *a = b / nk;
        }
        for (a, b) in th.pos.iter_mut().zip(&acc_p) {
            *a = b / nk;
        }
        th.mu = acc_mu / nk;
    }
}
