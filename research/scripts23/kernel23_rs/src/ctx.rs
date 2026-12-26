//! Proximity neighbourhoods.  mode 0 = none (frequency + position baseline),
//! mode 1 = V8.5 symmetric field 0.90^d cut at 0.1, mode 2 = V8.6 forward operator
//! (3 units back, halving).  Weights are normalised over the neighbours that exist.

pub const SYM_REACH: usize = 21; // 0.9^21 = 0.109 >= 0.1 > 0.9^22
pub const FWD_REACH: usize = 3;

pub struct Ctx {
    pub mode: i32,
    sym: [f64; SYM_REACH + 1],
    fwd: [f64; FWD_REACH + 1],
}

impl Ctx {
    pub fn new(mode: i32) -> Self {
        let mut sym = [0.0; SYM_REACH + 1];
        for d in 1..=SYM_REACH {
            sym[d] = 0.9f64.powi(d as i32);
        }
        let mut fwd = [0.0; FWD_REACH + 1];
        for d in 1..=FWD_REACH {
            fwd[d] = 0.5f64.powi(d as i32 - 1);
        }
        Ctx { mode, sym, fwd }
    }

    /// Calls f(j, normalised weight) for every neighbour of i inside [s, e).
    /// Returns false if i has no neighbour.
    #[inline]
    pub fn each<F: FnMut(usize, f64)>(&self, i: usize, s: usize, e: usize, mut f: F) -> bool {
        match self.mode {
            1 => {
                let lo = if i >= s + SYM_REACH { i - SYM_REACH } else { s };
                let hi = (i + SYM_REACH + 1).min(e);
                let mut tot = 0.0;
                for j in lo..hi {
                    if j != i {
                        tot += self.sym[if j > i { j - i } else { i - j }];
                    }
                }
                if tot <= 0.0 {
                    return false;
                }
                for j in lo..hi {
                    if j != i {
                        f(j, self.sym[if j > i { j - i } else { i - j }] / tot);
                    }
                }
                true
            }
            2 => {
                let lo = if i >= s + FWD_REACH { i - FWD_REACH } else { s };
                if lo >= i {
                    return false;
                }
                let mut tot = 0.0;
                for j in lo..i {
                    tot += self.fwd[i - j];
                }
                for j in lo..i {
                    f(j, self.fwd[i - j] / tot);
                }
                true
            }
            _ => false,
        }
    }
}
