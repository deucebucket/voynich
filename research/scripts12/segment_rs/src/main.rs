//! Unsupervised word segmentation: Dirichlet-process unigram model, Gibbs sampler
//! with annealing (Goldwater, Griffiths & Johnson 2009, unigram model).
//!
//! usage: segment_rs <input> <output> <iters> <seed> <alpha> <p_stop>
//! input : one utterance per line, units as space-separated non-negative ints
//! output: one line per utterance, the word lengths of the final sample
//!
//! Model: P(w) = (n_w + alpha * P0(w)) / (N + alpha),
//!        P0(w) = p_stop * (1 - p_stop)^(len-1) * prod_c P(c), P(c) = unit frequency.
//! Utterance ends are fixed boundaries.  No std-external crates.
use std::collections::HashMap;
use std::env;
use std::fs;
use std::io::Write;

struct Rng(u64);
impl Rng {
    fn next(&mut self) -> f64 {
        // xorshift64*
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        let x = self.0.wrapping_mul(0x2545F4914F6CDD1D);
        (x >> 11) as f64 / (1u64 << 53) as f64
    }
}

struct Model {
    counts: HashMap<Box<[u16]>, u32>,
    total: f64,
    alpha: f64,
    p_stop: f64,
}

impl Model {
    fn count(&self, w: &[u16]) -> f64 {
        *self.counts.get(w).unwrap_or(&0) as f64
    }
    fn add(&mut self, w: &[u16]) {
        if let Some(c) = self.counts.get_mut(w) {
            *c += 1;
        } else {
            self.counts.insert(w.into(), 1);
        }
        self.total += 1.0;
    }
    fn remove(&mut self, w: &[u16]) {
        let c = self.counts.get_mut(w).expect("removing unseen word");
        *c -= 1;
        if *c == 0 {
            self.counts.remove(w);
        }
        self.total -= 1.0;
    }
}

fn main() {
    let a: Vec<String> = env::args().collect();
    if a.len() < 7 {
        eprintln!("usage: segment_rs <input> <output> <iters> <seed> <alpha> <p_stop>");
        std::process::exit(2);
    }
    let iters: usize = a[3].parse().unwrap();
    let seed: u64 = a[4].parse().unwrap();
    let alpha: f64 = a[5].parse().unwrap();
    let p_stop: f64 = a[6].parse().unwrap();
    let text = fs::read_to_string(&a[1]).unwrap();
    let utts: Vec<Vec<u16>> = text
        .lines()
        .map(|l| l.split_whitespace().map(|x| x.parse().unwrap()).collect())
        .collect();

    // unit log-probabilities and per-utterance prefix sums of them
    let kmax = utts.iter().flatten().map(|&x| x as usize).max().unwrap_or(0) + 1;
    let mut uc = vec![0f64; kmax];
    let mut n_units = 0f64;
    for u in &utts {
        for &c in u {
            uc[c as usize] += 1.0;
            n_units += 1.0;
        }
    }
    let lp: Vec<f64> = uc.iter().map(|&c| if c > 0.0 { (c / n_units).ln() } else { 0.0 }).collect();
    let pre: Vec<Vec<f64>> = utts
        .iter()
        .map(|u| {
            let mut p = vec![0f64; u.len() + 1];
            for (i, &c) in u.iter().enumerate() {
                p[i + 1] = p[i] + lp[c as usize];
            }
            p
        })
        .collect();
    let l_stop = p_stop.ln();
    let l_cont = (1.0 - p_stop).ln();
    let p0 = |ui: usize, s: usize, e: usize| -> f64 {
        (l_stop + l_cont * ((e - s - 1) as f64) + pre[ui][e] - pre[ui][s]).exp()
    };

    let mut rng = Rng(seed.wrapping_mul(0x9E3779B97F4A7C15) | 1);
    for _ in 0..20 {
        rng.next();
    }
    // b[ui][i] = true iff there is a boundary after unit i (i in 0..len-1; last is fixed true)
    let mut b: Vec<Vec<bool>> = utts
        .iter()
        .map(|u| {
            let n = u.len();
            (0..n).map(|i| i + 1 == n || rng.next() < 0.33).collect()
        })
        .collect();
    let mut m = Model { counts: HashMap::new(), total: 0.0, alpha, p_stop };
    let _ = m.p_stop;
    for (ui, u) in utts.iter().enumerate() {
        let mut s = 0;
        for i in 0..u.len() {
            if b[ui][i] {
                m.add(&u[s..i + 1]);
                s = i + 1;
            }
        }
    }

    for it in 0..iters {
        // annealing: inverse temperature climbs 0.1 -> 1.0 over the first 80%, then 1.0
        let frac = it as f64 / (iters as f64 * 0.8);
        let inv_t = if frac >= 1.0 { 1.0 } else { 0.1 + 0.9 * (frac * 10.0).floor() / 10.0 };
        for ui in 0..utts.len() {
            let u = &utts[ui];
            let n = u.len();
            if n < 2 {
                continue;
            }
            for i in 0..n - 1 {
                // word start to the left of site i, word end to the right
                let mut s = i;
                while s > 0 && !b[ui][s - 1] {
                    s -= 1;
                }
                let mut e = i + 1;
                while !b[ui][e] {
                    e += 1;
                }
                let e = e + 1; // exclusive
                let w1 = &u[s..e];
                let w2 = &u[s..i + 1];
                let w3 = &u[i + 1..e];
                if b[ui][i] {
                    m.remove(w2);
                    m.remove(w3);
                } else {
                    m.remove(w1);
                }
                let nt = m.total;
                let p1 = (m.count(w1) + alpha * p0(ui, s, e)) / (nt + alpha);
                let same = if w2 == w3 { 1.0 } else { 0.0 };
                let p2 = (m.count(w2) + alpha * p0(ui, s, i + 1)) / (nt + alpha)
                    * (m.count(w3) + same + alpha * p0(ui, i + 1, e)) / (nt + 1.0 + alpha);
                let (q1, q2) = (p1.powf(inv_t), p2.powf(inv_t));
                let split = rng.next() * (q1 + q2) < q2;
                b[ui][i] = split;
                if split {
                    m.add(w2);
                    m.add(w3);
                } else {
                    m.add(w1);
                }
            }
        }
    }

    let mut out = fs::File::create(&a[2]).unwrap();
    for (ui, u) in utts.iter().enumerate() {
        let mut lens: Vec<String> = Vec::new();
        let mut s = 0;
        for i in 0..u.len() {
            if b[ui][i] {
                lens.push((i + 1 - s).to_string());
                s = i + 1;
            }
        }
        writeln!(out, "{}", lens.join(" ")).unwrap();
    }
}
