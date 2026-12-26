//! Annealed type-by-type search for the role assignment that maximises the fit-half
//! gain  sum_i ln p(role_i | context) - sum_k N_k ln(N_k / N).
use crate::ctx::Ctx;
use crate::rng::Rng;

pub struct Data<'a> {
    pub n: usize,
    pub v: usize,
    pub w: &'a [i32],
    pub ss: &'a [i32],
    pub se: &'a [i32],
    pub bin: &'a [i32],
    pub fixed: &'a [u8],
}

pub struct Theta {
    pub k1: usize,
    pub nb: usize,
    pub a: Vec<f64>,
    pub pos: Vec<f64>,
    pub mu: f64,
}

pub struct Opts<'a> {
    pub a_ref: &'a [f64],
    pub p_ref: &'a [f64],
    pub prior_a: f64,
    pub prior_p: f64,
    pub sweeps: usize,
    pub burn: usize,
    pub t0: f64,
}

fn xlogx(x: f64) -> f64 {
    if x > 0.0 { x * x.ln() } else { 0.0 }
}

struct State {
    r: Vec<i32>,
    acc: Vec<f64>,
    logp: Vec<f64>,
    has: Vec<bool>,
    cnt: Vec<f64>,
}

#[inline]
fn prob(th: &Theta, has: bool, b: usize, k: usize, acc: f64) -> f64 {
    let p0 = th.pos[b * th.k1 + k];
    if has { th.mu * p0 + (1.0 - th.mu) * acc } else { p0 }
}

fn refresh(d: &Data, cx: &Ctx, th: &Theta, st: &mut State) {
    let k1 = th.k1;
    for x in st.acc.iter_mut() {
        *x = 0.0;
    }
    for i in 0..d.n {
        let row = i * k1;
        let (acc, r) = (&mut st.acc, &st.r);
        let has = cx.each(i, d.ss[i] as usize, d.se[i] as usize, |j, l| {
            let a = r[j] as usize * k1;
            for k in 0..k1 {
                acc[row + k] += l * th.a[a + k];
            }
        });
        st.has[i] = has;
        let k = st.r[i] as usize;
        st.logp[i] = prob(th, has, d.bin[i] as usize, k, st.acc[row + k]).ln();
    }
}

fn m_step(d: &Data, cx: &Ctx, th: &mut Theta, st: &State, o: &Opts) {
    let k1 = th.k1;
    let mut ca: Vec<f64> = o.a_ref.iter().map(|x| o.prior_a * x + 0.01).collect();
    let mut cp: Vec<f64> = o.p_ref.iter().map(|x| o.prior_p * x + 0.01).collect();
    let (mut s0, mut sn) = (0.0, 0.0);
    for i in 0..d.n {
        let k = st.r[i] as usize;
        let b = d.bin[i] as usize;
        if !st.has[i] {
            cp[b * k1 + k] += 1.0;
            continue;
        }
        let p0 = th.mu * th.pos[b * k1 + k];
        let pt = p0 + (1.0 - th.mu) * st.acc[i * k1 + k];
        cp[b * k1 + k] += p0 / pt;
        s0 += p0 / pt;
        sn += 1.0;
        let sc = (1.0 - th.mu) / pt;
        cx.each(i, d.ss[i] as usize, d.se[i] as usize, |j, l| {
            let a = st.r[j] as usize * k1 + k;
            ca[a] += sc * l * th.a[a];
        });
    }
    for row in ca.chunks_mut(k1) {
        let s: f64 = row.iter().sum();
        row.iter_mut().for_each(|x| *x /= s);
    }
    for row in cp.chunks_mut(k1) {
        let s: f64 = row.iter().sum();
        row.iter_mut().for_each(|x| *x /= s);
    }
    th.a = ca;
    th.pos = cp;
    if cx.mode != 0 && sn > 0.0 {
        th.mu = (s0 / sn).clamp(0.02, 0.98);
    }
}

pub fn gain_bits(st: &State, n: usize) -> f64 {
    let lp: f64 = st.logp.iter().sum();
    let h: f64 = st.cnt.iter().map(|&c| xlogx(c)).sum();
    let nf = n as f64;
    (lp - h + xlogx(nf)) / nf / std::f64::consts::LN_2
}

/// Returns (type roles, theta, role counts, fit gain in bits per unit).
pub fn run(d: &Data, k: usize, mode: i32, o: &Opts, seed: u64) -> (Vec<i32>, Theta, Vec<f64>, f64) {
    let k1 = k + 1;
    let nb = o.p_ref.len() / k1;
    let cx = Ctx::new(mode);
    let mut rng = Rng::new(seed);
    let mut th = Theta { k1, nb, a: o.a_ref.to_vec(), pos: o.p_ref.to_vec(), mu: if mode == 0 { 1.0 } else { 0.5 } };

    // occurrences and context entries per type (CSR)
    let mut occ_off = vec![0usize; d.v + 1];
    for &x in d.w {
        occ_off[x as usize + 1] += 1;
    }
    for t in 0..d.v {
        occ_off[t + 1] += occ_off[t];
    }
    let mut fill = occ_off.clone();
    let mut occ = vec![0u32; d.n];
    for (i, &x) in d.w.iter().enumerate() {
        occ[fill[x as usize]] = i as u32;
        fill[x as usize] += 1;
    }
    let mut trip: Vec<(i32, u32, f32)> = Vec::new();
    let mut tmp: Vec<(i32, f64)> = Vec::new();
    for i in 0..d.n {
        tmp.clear();
        cx.each(i, d.ss[i] as usize, d.se[i] as usize, |j, l| tmp.push((d.w[j], l)));
        tmp.sort_unstable_by_key(|x| x.0);
        let mut q = 0;
        while q < tmp.len() {
            let ty = tmp[q].0;
            let mut l = 0.0;
            while q < tmp.len() && tmp[q].0 == ty {
                l += tmp[q].1;
                q += 1;
            }
            trip.push((ty, i as u32, l as f32));
        }
    }
    let mut ent_off = vec![0usize; d.v + 1];
    for t in &trip {
        ent_off[t.0 as usize + 1] += 1;
    }
    for t in 0..d.v {
        ent_off[t + 1] += ent_off[t];
    }
    let mut fill = ent_off.clone();
    let mut ent_tok = vec![0u32; trip.len()];
    let mut ent_l = vec![0f32; trip.len()];
    for t in &trip {
        let p = fill[t.0 as usize];
        ent_tok[p] = t.1;
        ent_l[p] = t.2;
        fill[t.0 as usize] += 1;
    }
    drop(trip);

    // initial assignment
    let mut z = vec![k as i32; d.v];
    let mut free: Vec<usize> = Vec::new();
    for t in 0..d.v {
        if d.fixed[t] == 0 && occ_off[t + 1] > occ_off[t] {
            z[t] = rng.below(k) as i32;
            free.push(t);
        }
    }
    let mut st = State {
        r: d.w.iter().map(|&x| z[x as usize]).collect(),
        acc: vec![0.0; d.n * k1],
        logp: vec![0.0; d.n],
        has: vec![false; d.n],
        cnt: vec![0.0; k1],
    };
    for &x in &st.r {
        st.cnt[x as usize] += 1.0;
    }
    refresh(d, &cx, &th, &mut st);

    let mut lself = vec![0f64; d.n];
    let mut delta = vec![0f64; k];
    let greedy_from = o.sweeps.saturating_sub(3);
    for sweep in 0..o.sweeps {
        let temp = if sweep >= greedy_from {
            0.0
        } else {
            let f = sweep as f64 / (greedy_from.max(2) - 1) as f64;
            o.t0 * (0.05f64 / o.t0).powf(f.min(1.0))
        };
        rng.shuffle(&mut free);
        for &t in &free {
            let k0 = z[t] as usize;
            let (e0, e1) = (ent_off[t], ent_off[t + 1]);
            let (o0, o1) = (occ_off[t], occ_off[t + 1]);
            let c = (o1 - o0) as f64;
            for x in delta.iter_mut() {
                *x = 0.0;
            }
            for e in e0..e1 {
                let i = ent_tok[e] as usize;
                let l = ent_l[e] as f64;
                if d.w[i] as usize == t {
                    lself[i] = l;
                    continue;
                }
                let ri = st.r[i] as usize;
                let b = d.bin[i] as usize;
                let base = st.acc[i * k1 + ri] - l * th.a[k0 * k1 + ri];
                for kc in 0..k {
                    if kc != k0 {
                        delta[kc] += prob(&th, true, b, ri, base + l * th.a[kc * k1 + ri]).ln() - st.logp[i];
                    }
                }
            }
            for q in o0..o1 {
                let i = occ[q] as usize;
                let l = lself[i];
                let b = d.bin[i] as usize;
                for kc in 0..k {
                    if kc != k0 {
                        let acc = st.acc[i * k1 + kc] + l * (th.a[kc * k1 + kc] - th.a[k0 * k1 + kc]);
                        delta[kc] += prob(&th, st.has[i], b, kc, acc).ln() - st.logp[i];
                    }
                }
            }
            let (n0, h0) = (st.cnt[k0], xlogx(st.cnt[k0]));
            for kc in 0..k {
                if kc != k0 {
                    delta[kc] -= xlogx(n0 - c) + xlogx(st.cnt[kc] + c) - h0 - xlogx(st.cnt[kc]);
                }
            }
            // choose
            let mut kn = k0;
            if temp <= 0.0 {
                let mut best = 0.0;
                for kc in 0..k {
                    if kc != k0 && delta[kc] > best {
                        best = delta[kc];
                        kn = kc;
                    }
                }
            } else {
                let mx = delta.iter().cloned().fold(0.0, f64::max);
                let mut tot = 0.0;
                for kc in 0..k {
                    delta[kc] = ((delta[kc] - mx) / temp).exp();
                    tot += delta[kc];
                }
                let mut u = rng.unif() * tot;
                for kc in 0..k {
                    u -= delta[kc];
                    if u <= 0.0 {
                        kn = kc;
                        break;
                    }
                }
            }
            if kn != k0 {
                for e in e0..e1 {
                    let i = ent_tok[e] as usize;
                    let l = ent_l[e] as f64;
                    for kk in 0..k1 {
                        st.acc[i * k1 + kk] += l * (th.a[kn * k1 + kk] - th.a[k0 * k1 + kk]);
                    }
                }
                z[t] = kn as i32;
                st.cnt[k0] -= c;
                st.cnt[kn] += c;
                for q in o0..o1 {
                    st.r[occ[q] as usize] = kn as i32;
                }
                for e in e0..e1 {
                    let i = ent_tok[e] as usize;
                    let ri = st.r[i] as usize;
                    st.logp[i] = prob(&th, st.has[i], d.bin[i] as usize, ri, st.acc[i * k1 + ri]).ln();
                }
                for q in o0..o1 {
                    let i = occ[q] as usize;
                    st.logp[i] = prob(&th, st.has[i], d.bin[i] as usize, kn, st.acc[i * k1 + kn]).ln();
                }
            }
            for q in o0..o1 {
                lself[occ[q] as usize] = 0.0;
            }
        }
        if sweep >= o.burn {
            m_step(d, &cx, &mut th, &st, o);
        }
        refresh(d, &cx, &th, &mut st);
    }
    let g = gain_bits(&st, d.n);
    (z, th, st.cnt, g)
}
