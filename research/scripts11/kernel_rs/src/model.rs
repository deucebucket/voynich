//! The placement model.
//!
//! p(z_i = k | history) = mu * Pos[bin_i][k]
//!                      + (1 - mu) * sum_{d=1..D} lambda_d * A[s_{i-d}][k]
//! lambda_d is proportional to rho^(d-1) (geometric decay, normalised over d = 1..D);
//! s_{i-d} is the slot of the token d places back, or the BOS row (index K) when that
//! place is before the start of the unit.
pub struct Theta {
    pub k: usize,
    pub nbins: usize,
    pub a: Vec<f64>,   // (k+1) x k, row k = BOS
    pub pos: Vec<f64>, // nbins x k
    pub mu: f64,
    pub lam: Vec<f64>,  // lam[d-1], d = 1..D
    pub tail: Vec<f64>, // tail[j] = sum of lam[j..]
}

impl Theta {
    pub fn set_decay(&mut self, rho: f64, dmax: usize) {
        let mut lam = vec![0.0; dmax];
        let mut w = 1.0;
        let mut tot = 0.0;
        for l in lam.iter_mut() {
            *l = w;
            tot += w;
            w *= rho;
        }
        for l in lam.iter_mut() {
            *l /= tot;
        }
        let mut tail = vec![0.0; dmax + 1];
        for j in (0..dmax).rev() {
            tail[j] = tail[j + 1] + lam[j];
        }
        self.lam = lam;
        self.tail = tail;
    }

    /// Probability of slot zi at token i given the current slots z.
    #[inline]
    pub fn prob(&self, i: usize, zi: usize, z: &[u8], ustart: &[u32], bin: &[u8]) -> f64 {
        let k = self.k;
        let avail = i - ustart[i] as usize;
        let dmax = self.lam.len();
        let m = if avail < dmax { avail } else { dmax };
        let mut acc = 0.0;
        for d in 1..=m {
            acc += self.lam[d - 1] * self.a[z[i - d] as usize * k + zi];
        }
        if m < dmax {
            acc += self.tail[m] * self.a[k * k + zi];
        }
        self.mu * self.pos[bin[i] as usize * k + zi] + (1.0 - self.mu) * acc
    }
}
