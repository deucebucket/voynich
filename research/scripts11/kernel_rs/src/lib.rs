//! C ABI for the role-consensus Gibbs kernel (called from Python through ctypes).
mod model;
mod rng;
mod sampler;

use model::Theta;
use sampler::{Data, Hyper, Out};
use std::slice;

/// All arrays are caller-owned.  theta_a ((k+1)*k), theta_p (nbins*k) and mu are read as
/// the starting / clamped structure and overwritten with the post-burn mean when
/// learn_theta != 0.  z_init may be null (random start).  gprior may be null; otherwise it
/// holds ng*k log-weights added to each group's slot scores (the repetition prior).
#[no_mangle]
pub unsafe extern "C" fn rc_fit(
    n: i32, v: i32, k: i32, nbins: i32,
    w: *const i32, ustart: *const i32, bin: *const i32, group: *const i32, ng: i32,
    rho: f64, dmax: i32, alpha_a: f64, alpha_p: f64, beta: f64,
    learn_theta: i32, learn_mu: i32, emit: i32,
    theta_a: *mut f64, theta_p: *mut f64, mu: *mut f64,
    sweeps: i32, burn: i32, anneal_t0: f64, seed: u64, z_init: *const i32, gprior: *const f64,
    out_z: *mut i32, out_marg: *mut f32, out_cent: *mut f32, out_trace: *mut f64,
) -> i32 {
    let (n, v, k, nbins, ng) = (n as usize, v as usize, k as usize, nbins as usize, ng as usize);
    let w = slice::from_raw_parts(w, n);
    let us_i = slice::from_raw_parts(ustart, n);
    let bin_i = slice::from_raw_parts(bin, n);
    let group = slice::from_raw_parts(group, n);
    let us: Vec<u32> = us_i.iter().map(|&x| x as u32).collect();
    let bins: Vec<u8> = bin_i.iter().map(|&x| x as u8).collect();
    let mut uend = vec![0u32; n];
    let mut end = n;
    for i in (0..n).rev() {
        if i + 1 < n && us[i + 1] != us[i] {
            end = i + 1;
        }
        uend[i] = end as u32;
    }
    let mut g_off = vec![0u32; ng + 1];
    for &g in group {
        g_off[g as usize + 1] += 1;
    }
    for g in 0..ng {
        g_off[g + 1] += g_off[g];
    }
    let mut fill = g_off.clone();
    let mut g_tok = vec![0u32; n];
    for (i, &g) in group.iter().enumerate() {
        g_tok[fill[g as usize] as usize] = i as u32;
        fill[g as usize] += 1;
    }
    let d = Data { n, v, w, ustart: &us, uend, bin: &bins, g_off, g_tok };
    let ta = slice::from_raw_parts_mut(theta_a, (k + 1) * k);
    let tp = slice::from_raw_parts_mut(theta_p, nbins * k);
    let mut th = Theta { k, nbins, a: ta.to_vec(), pos: tp.to_vec(), mu: *mu, lam: vec![], tail: vec![] };
    th.set_decay(rho, dmax.max(1) as usize);
    let h = Hyper {
        alpha_a, alpha_p, beta,
        learn_theta: learn_theta != 0, learn_mu: learn_mu != 0, emit: emit != 0,
        sweeps: sweeps as usize, burn: burn as usize, anneal_t0,
    };
    let zi = if z_init.is_null() { None } else { Some(slice::from_raw_parts(z_init, n)) };
    let mut out = Out {
        z: slice::from_raw_parts_mut(out_z, n),
        marg: slice::from_raw_parts_mut(out_marg, n * k),
        cent: slice::from_raw_parts_mut(out_cent, n),
        trace: slice::from_raw_parts_mut(out_trace, sweeps as usize),
    };
    let gp = if gprior.is_null() { None } else { Some(slice::from_raw_parts(gprior, ng * k)) };
    sampler::run(&d, &mut th, &h, seed, zi, gp, &mut out);
    ta.copy_from_slice(&th.a);
    tp.copy_from_slice(&th.pos);
    *mu = th.mu;
    0
}
