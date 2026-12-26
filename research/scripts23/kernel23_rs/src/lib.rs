//! Round 23 kernel: role-assignment fit, held-out scoring, frame completeness.
//! Called from scripts23/sf23/kernel.py through ctypes.
mod ctx;
mod fit;
mod frames;
mod rng;
use std::slice;

/// Fit one half.  out_scal = [mu, fit gain bits/unit].
#[no_mangle]
pub unsafe extern "C" fn sf_fit(
    n: i32, v: i32, k: i32, nb: i32, mode: i32,
    w: *const i32, ss: *const i32, se: *const i32, bin: *const i32, fixed: *const u8,
    a_ref: *const f64, p_ref: *const f64, prior_a: f64, prior_p: f64,
    sweeps: i32, burn: i32, t0: f64, seed: u64,
    out_z: *mut i32, out_a: *mut f64, out_p: *mut f64, out_pi: *mut f64, out_scal: *mut f64,
) -> i32 {
    let (n, v, k, nb) = (n as usize, v as usize, k as usize, nb as usize);
    let k1 = k + 1;
    let d = fit::Data {
        n, v,
        w: slice::from_raw_parts(w, n),
        ss: slice::from_raw_parts(ss, n),
        se: slice::from_raw_parts(se, n),
        bin: slice::from_raw_parts(bin, n),
        fixed: slice::from_raw_parts(fixed, v),
    };
    let o = fit::Opts {
        a_ref: slice::from_raw_parts(a_ref, k1 * k1),
        p_ref: slice::from_raw_parts(p_ref, nb * k1),
        prior_a, prior_p,
        sweeps: sweeps as usize, burn: burn as usize, t0,
    };
    let (z, th, cnt, g) = fit::run(&d, k, mode, &o, seed);
    slice::from_raw_parts_mut(out_z, v).copy_from_slice(&z);
    slice::from_raw_parts_mut(out_a, k1 * k1).copy_from_slice(&th.a);
    slice::from_raw_parts_mut(out_p, nb * k1).copy_from_slice(&th.pos);
    let tot: f64 = cnt.iter().sum::<f64>() + 0.5 * k1 as f64;
    let pi = slice::from_raw_parts_mut(out_pi, k1);
    for i in 0..k1 {
        pi[i] = (cnt[i] + 0.5) / tot;
    }
    let sc = slice::from_raw_parts_mut(out_scal, 2);
    sc[0] = th.mu;
    sc[1] = g;
    0
}

/// Mean gain (bits per unit) of a role sequence under a fitted structure.
#[no_mangle]
pub unsafe extern "C" fn sf_score(
    n: i32, k1: i32, nb: i32, mode: i32,
    r: *const i32, ss: *const i32, se: *const i32, bin: *const i32,
    a: *const f64, p: *const f64, mu: f64, pi: *const f64,
) -> f64 {
    let (n, k1, nb) = (n as usize, k1 as usize, nb as usize);
    let r = slice::from_raw_parts(r, n);
    let ss = slice::from_raw_parts(ss, n);
    let se = slice::from_raw_parts(se, n);
    let bin = slice::from_raw_parts(bin, n);
    let a = slice::from_raw_parts(a, k1 * k1);
    let p = slice::from_raw_parts(p, nb * k1);
    let pi = slice::from_raw_parts(pi, k1);
    let cx = ctx::Ctx::new(mode);
    let mut tot = 0.0;
    for i in 0..n {
        let k = r[i] as usize;
        let mut acc = 0.0;
        let has = cx.each(i, ss[i] as usize, se[i] as usize, |j, l| acc += l * a[r[j] as usize * k1 + k]);
        let p0 = p[bin[i] as usize * k1 + k];
        let pr = if has { mu * p0 + (1.0 - mu) * acc } else { p0 };
        tot += (pr / pi[k]).log2();
    }
    tot / n.max(1) as f64
}

/// Frame completeness.  out = [sentences of 2+ units, with core, with structure, with both].
#[no_mangle]
pub unsafe extern "C" fn sf_frames(n: i32, r1: *const i32, ss: *const i32, se: *const i32, out: *mut f64) -> i32 {
    let n = n as usize;
    let r = slice::from_raw_parts(r1, n);
    let ss = slice::from_raw_parts(ss, n);
    let se = slice::from_raw_parts(se, n);
    let out = slice::from_raw_parts_mut(out, 4);
    out.iter_mut().for_each(|x| *x = 0.0);
    let mut buf = Vec::new();
    let mut i = 0;
    while i < n {
        let (s, e) = (ss[i] as usize, se[i] as usize);
        if e - s >= 2 {
            let (core, st) = frames::sentence(&r[s..e], &mut buf);
            out[0] += 1.0;
            out[1] += core as u8 as f64;
            out[2] += st as u8 as f64;
            out[3] += (core && st) as u8 as f64;
        }
        i = e;
    }
    0
}
