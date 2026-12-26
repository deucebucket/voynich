//! Frame completeness on R1 role ids (0 FUNCTION, 1 ENTITY, 2 ACTION, 3 MODIFIER,
//! 4 SELF, 5 OTHER, 6 OPERATOR, 7 RARE).  Templates: results23/role_collapse_R1.json.

const TEMPLATES: [&[i32]; 6] = [
    &[2, 1],       // METHOD_ACQUISITION (FAREWELL [2,1,1] is contained in it)
    &[4, 2, 1],    // DIVESTITURE
    &[4, 6, 2, 3], // EXHAUSTION
    &[6, 1],       // NO_EXIT
    &[4, 3],       // SELF_NULLIFY
    &[3, 6, 4],    // SELF_REMOVAL
];

fn content(r: i32) -> bool {
    (1..=5).contains(&r)
}

/// (has core items, matches a structure) for one sentence.
pub fn sentence(r: &[i32], buf: &mut Vec<i32>) -> (bool, bool) {
    let core = r.contains(&1) && r.contains(&2);
    buf.clear();
    buf.extend(r.iter().copied().filter(|&x| x != 0));
    let mut st = false;
    'outer: for t in TEMPLATES.iter() {
        if buf.len() >= t.len() {
            for s in 0..=(buf.len() - t.len()) {
                if &buf[s..s + t.len()] == *t {
                    st = true;
                    break 'outer;
                }
            }
        }
    }
    if !st && r.len() >= 3 {
        // CHOPPER_SPLIT
        for p in 1..r.len() - 1 {
            if r[p] == 6 && r[..p].iter().any(|&x| content(x)) && r[p + 1..].iter().any(|&x| content(x)) {
                st = true;
                break;
            }
        }
    }
    (core, st)
}
