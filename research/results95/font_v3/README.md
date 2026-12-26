# Voynich Workshop font v3

Project request: a cleaned, faithful recreation of the script as a font, built from the best instances of each symbol with look-alikes kept to the side, checked by eye, and fit to distribute. [project hypothesis, see Research Questions in the ledger]

Project request: one unified font, and one font for each scribe.

Six installable families with the same glyph set, encoding, vertical metrics, EVA input rules and kerning (switch the font and the text stays the same):

| Family | Folder | Own masters | Fallbacks |
|---|---|---|---|
| Voynich Workshop | `fonts/VoynichWorkshop/` (VoynichWorkshop.otf / .ttf / .woff2; `_dashboard.ttf` adds the round-22 cluster glyphs) | all-hands masters | - |
| Voynich Workshop Hand 1 | `fonts/VoynichWorkshop-Hand1/` (VoynichWorkshop-Hand1.otf / .ttf / .woff2; `_dashboard.ttf` adds the round-22 cluster glyphs) | 23 | 1 |
| Voynich Workshop Hand 2 | `fonts/VoynichWorkshop-Hand2/` (VoynichWorkshop-Hand2.otf / .ttf / .woff2; `_dashboard.ttf` adds the round-22 cluster glyphs) | 20 | 4 |
| Voynich Workshop Hand 3 | `fonts/VoynichWorkshop-Hand3/` (VoynichWorkshop-Hand3.otf / .ttf / .woff2; `_dashboard.ttf` adds the round-22 cluster glyphs) | 19 | 5 |
| Voynich Workshop Hand 4 | `fonts/VoynichWorkshop-Hand4/` (VoynichWorkshop-Hand4.otf / .ttf / .woff2; `_dashboard.ttf` adds the round-22 cluster glyphs) | 0 | 25 |
| Voynich Workshop Hand 5 | `fonts/VoynichWorkshop-Hand5/` (VoynichWorkshop-Hand5.otf / .ttf / .woff2; `_dashboard.ttf` adds the round-22 cluster glyphs) | 14 | 10 |

Hand 4 has no aligned text page in the round-22 set (its pages are zodiac / astronomical rings and labels), so 'Voynich Workshop Hand 4' is the unified font under another name, kept so the six families are complete; every glyph in it is a fallback. Hand fonts list their fallbacks in `fallbacks.json` and in the font's name-table description.

Licence: SIL Open Font License 1.1 (`OFL.txt`), no Reserved Font Name. Provenance: every traced outline comes from the Beinecke Rare Book & Manuscript Library's open-access images of MS 408 (Yale's open access policy: "Open access digital images may be used by anyone for any purpose", guides.library.yale.edu/openaccess; the Beinecke asks that it be cited as the source). No outline from any other font was used. Please credit: Beinecke Rare Book & Manuscript Library, Yale University, MS 408.

## Typing

Type EVA (Zandbergen-Landini) and the glyphs appear: `daiin.chol` -> d a i i n, a word space, the ch bench, o, l. The benches `ch sh cth ckh cph cfh` and the odd-glyph codes `@nnn;` form ligatures automatically (features `rlig` and `liga`); `qo` stays q + o; `.` and `-` are word spaces, `,` a half space; `!`, `%`, `{`, `}` are zero-width (IVTFF markup). `c'h` also gives sh.

Stylistic sets (keep 'like ones to the side'): ss01 flat-bar gallows (p f t), ss02 hook gallows (p f t), ss03 mixed p (median of all p forms), ss04 paragraph (roofed) gallows; `salt` offers every alternate of a glyph. Each alternate also has its own code point (below).

Metrics: units per em 1000, x-height 400 (ink height of the 'o' master), gallows ascender median 1168, line ascent 1500 / descent -750. Sidebearings 17 units and word space 376 units from the measured ink gaps (median gap inside a word 0.087 x-height, between words 1.028; round 81 measured 0.083 and 0.966 piece widths), 29 kerning pairs (pairs with >= 40 measured gaps whose median differs from the overall median; gallows excluded).

## Glyphs

130 glyphs: 26 base letters, 6 bench ligatures, 1 plume mark, 89 ZL odd-glyph codes (36 attested at least twice in ZL, 53 one-offs = the extended set), 8 alternates; 123 traced, 7 numbered placeholder boxes (untraced codes).

Code points: base letters at their ASCII position and at U+E200+ASCII; plume `'` and U+E227; ligatures U+E301-E306; ZL odd glyph @nnn at U+E400+nnn (the number is the EVA code); alternates U+E500-E50B. Where Kreative Korp's 'Voynich Unicode' mapping has the same character (lowercase EVA letters, the apostrophe, @130-@255) its plane-15 code point is a second cmap entry, so text encoded for that font also displays (code point numbers only; no outlines taken).

| glyph | kind | typed EVA | code points | Kreative Korp | v3 source | alternates |
|---|---|---|---|---|---|---|
| a | base | `a` | U+0061 U+E261 | U+FF410 | v3 unified master |  |
| b | base | `b` | U+0062 U+E262 | U+FF408 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| c | base | `c` | U+0063 U+E263 | U+FF40C | derived: left half of the ch (v3 hand-1 master, picked by the project owner as best (v3:VoynichWorkshop-Hand1:lig_ch)) |  |
| d | base | `d` | U+0064 U+E264 | U+FF409 | v3 unified master |  |
| e | base | `e` | U+0065 U+E265 | U+FF406 | v3 hand-1 master, picked by the project owner as best (v3:VoynichWorkshop-Hand1:e) |  |
| f | base | `f` | U+0066 U+E266 | U+FF420 | rebuilt after the project owner's -1: v2 shape | ss01: f_flatbar, ss02: f_hook, ss04: para_f |
| g | base | `g` | U+0067 U+E267 | U+FF40B | rebuilt after the project owner's -1: v2 shape |  |
| h | base | `h` | U+0068 U+E268 | U+FF40F | derived: right half of the ch (v3 hand-1 master, picked by the project owner as best (v3:VoynichWorkshop-Hand1:lig_ch)) |  |
| i | base | `i` | U+0069 U+E269 | U+FF400 | v3 unified master |  |
| j | base | `j` | U+006A U+E26A | U+FF402 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| k | base | `k` | U+006B U+E26B | U+FF422 | v3 hand-1 master, picked by the project owner as best (v3:VoynichWorkshop-Hand1:k) | ss04: para_k |
| l | base | `l` | U+006C U+E26C | U+FF41A | v3 unified master |  |
| m | base | `m` | U+006D U+E26D | U+FF404 | v3 unified master; repaired by hand (the project owner) |  |
| n | base | `n` | U+006E U+E26E | U+FF401 | v3 unified master |  |
| o | base | `o` | U+006F U+E26F | U+FF414 | v3 unified master |  |
| p | base | `p` | U+0070 U+E270 | U+FF421 | v2 shape | ss01: p_flatbar, ss02: p_hook, ss03: p_mixed, ss04: starter.p |
| q | base | `q` | U+0071 U+E271 | U+FF41D | v3 unified master; repaired by hand (the project owner) |  |
| r | base | `r` | U+0072 U+E272 | U+FF403 | v3 hand-3 master, picked by the project owner as best (v3:VoynichWorkshop-Hand3:r) |  |
| s | base | `s` | U+0073 U+E273 | U+FF40A | v3 hand-2 master, picked by the project owner as best (v3:VoynichWorkshop-Hand2:s) |  |
| t | base | `t` | U+0074 U+E274 | U+FF423 | v3 unified master | ss01: t_flatbar, ss02: t_hook, ss04: para_t |
| u | base | `u` | U+0075 U+E275 | U+FF411 | placeholder (untraced) |  |
| v | base | `v` | U+0076 U+E276 | U+FF41B | v2 shape |  |
| w | base | `w` | U+0077 U+E277 |  | placeholder (untraced) |  |
| x | base | `x` | U+0078 U+E278 | U+FF41C | v2 shape |  |
| y | base | `y` | U+0079 U+E279 | U+FF417 | v3 unified master |  |
| z | base | `z` | U+007A U+E27A | U+FF41E | placeholder (untraced) |  |
| plume | mark | `'` | U+0027 U+E227 | U+FF430 | v2 shape |  |
| lig_ch | ligature | `ch` | U+E301 |  | v3 hand-1 master, picked by the project owner as best (v3:VoynichWorkshop-Hand1:lig_ch) |  |
| lig_sh | ligature | `sh` | U+E302 |  | rebuilt after the project owner's -1: v2 shape |  |
| lig_cth | ligature | `cth` | U+E303 |  | v3 unified master |  |
| lig_ckh | ligature | `ckh` | U+E304 |  | v3 unified master |  |
| lig_cph | ligature | `cph` | U+E305 |  | v3 unified master |  |
| lig_cfh | ligature | `cfh` | U+E306 |  | v2 shape |  |
| at130 | odd (extended) | `@130;` | U+E482 | U+FF442 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at131 | odd (extended) | `@131;` | U+E483 | U+FF443 | v2 shape |  |
| at132 | odd (attested) | `@132;` | U+E484 | U+FF444 | v2 shape |  |
| at133 | odd (attested) | `@133;` | U+E485 | U+FF445 | alias of @196: v2 shape |  |
| at134 | odd (extended) | `@134;` | U+E486 | U+FF446 | v2 shape |  |
| at135 | odd (attested) | `@135;` | U+E487 | U+FF447 | v2 shape |  |
| at136 | odd (attested) | `@136;` | U+E488 | U+FF448 | v2 shape |  |
| at137 | odd (extended) | `@137;` | U+E489 | U+FF449 | v2 shape |  |
| at138 | odd (attested) | `@138;` | U+E48A | U+FF44A | v2 shape |  |
| at139 | odd (extended) | `@139;` | U+E48B | U+FF44B | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at140 | odd (attested) | `@140;` | U+E48C | U+FF44C | v2 shape |  |
| at145 | odd (attested) | `@145;` | U+E491 | U+FF451 | v2 shape |  |
| at146 | odd (attested) | `@146;` | U+E492 | U+FF452 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at147 | odd (extended) | `@147;` | U+E493 | U+FF453 | v2 shape |  |
| at148 | odd (attested) | `@148;` | U+E494 | U+FF454 | v2 shape |  |
| at149 | odd (extended) | `@149;` | U+E495 | U+FF455 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at150 | odd (attested) | `@150;` | U+E496 | U+FF456 | alias of ch: v3 hand-1 master, picked by the project owner as best (v3:VoynichWorkshop-Hand1:lig_ch) |  |
| at151 | odd (extended) | `@151;` | U+E497 | U+FF457 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at152 | odd (attested) | `@152;` | U+E498 | U+FF458 | v2 shape |  |
| at153 | odd (extended) | `@153;` | U+E499 | U+FF459 | v2 shape |  |
| at154 | odd (attested) | `@154;` | U+E49A | U+FF45A | v2 shape |  |
| at155 | odd (extended) | `@155;` | U+E49B | U+FF45B | v2 shape |  |
| at156 | odd (extended) | `@156;` | U+E49C | U+FF45C | v2 shape |  |
| at159 | odd (extended) | `@159;` | U+E49F | U+FF45F | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at161 | odd (extended) | `@161;` | U+E4A1 | U+FF461 | v2 shape |  |
| at162 | odd (attested) | `@162;` | U+E4A2 | U+FF462 | v2 shape |  |
| at163 | odd (extended) | `@163;` | U+E4A3 | U+FF463 | v2 shape |  |
| at164 | odd (attested) | `@164;` | U+E4A4 | U+FF464 | v2 shape |  |
| at165 | odd (extended) | `@165;` | U+E4A5 | U+FF465 | v2 shape |  |
| at166 | odd (attested) | `@166;` | U+E4A6 | U+FF466 | v2 shape |  |
| at167 | odd (attested) | `@167;` | U+E4A7 | U+FF467 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at168 | odd (attested) | `@168;` | U+E4A8 | U+FF468 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at169 | odd (attested) | `@169;` | U+E4A9 | U+FF469 | v2 shape |  |
| at170 | odd (attested) | `@170;` | U+E4AA | U+FF46A | v2 shape |  |
| at171 | odd (attested) | `@171;` | U+E4AB | U+FF46B | v2 shape |  |
| at172 | odd (attested) | `@172;` | U+E4AC | U+FF46C | v2 shape |  |
| at174 | odd (extended) | `@174;` | U+E4AE | U+FF46E | v2 shape |  |
| at175 | odd (attested) | `@175;` | U+E4AF | U+FF46F | alias of @174: v2 shape |  |
| at176 | odd (attested) | `@176;` | U+E4B0 | U+FF470 | v2 shape |  |
| at177 | odd (extended) | `@177;` | U+E4B1 | U+FF471 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at178 | odd (attested) | `@178;` | U+E4B2 | U+FF472 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at179 | odd (extended) | `@179;` | U+E4B3 | U+FF473 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at180 | odd (extended) | `@180;` | U+E4B4 | U+FF474 | v2 shape |  |
| at181 | odd (extended) | `@181;` | U+E4B5 | U+FF475 | v2 shape |  |
| at182 | odd (extended) | `@182;` | U+E4B6 | U+FF476 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at183 | odd (extended) | `@183;` | U+E4B7 | U+FF477 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at184 | odd (extended) | `@184;` | U+E4B8 | U+FF478 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at185 | odd (attested) | `@185;` | U+E4B9 | U+FF479 | v2 shape |  |
| at186 | odd (extended) | `@186;` | U+E4BA | U+FF47A | v2 shape |  |
| at187 | odd (extended) | `@187;` | U+E4BB | U+FF47B | alias of @138: v2 shape |  |
| at188 | odd (extended) | `@188;` | U+E4BC | U+FF47C | v2 shape |  |
| at189 | odd (extended) | `@189;` | U+E4BD | U+FF47D | v2 shape |  |
| at190 | odd (extended) | `@190;` | U+E4BE | U+FF47E | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at191 | odd (attested) | `@191;` | U+E4BF | U+FF47F | v2 shape |  |
| at192 | odd (attested) | `@192;` | U+E4C0 | U+FF480 | alias of @243: v2 shape |  |
| at193 | odd (extended) | `@193;` | U+E4C1 | U+FF481 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at194 | odd (attested) | `@194;` | U+E4C2 | U+FF482 | v2 shape |  |
| at195 | odd (extended) | `@195;` | U+E4C3 | U+FF483 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at196 | odd (attested) | `@196;` | U+E4C4 | U+FF484 | v2 shape |  |
| at197 | odd (attested) | `@197;` | U+E4C5 | U+FF485 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at199 | odd (extended) | `@199;` | U+E4C7 | U+FF487 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at200 | odd (extended) | `@200;` | U+E4C8 | U+FF488 | v2 shape |  |
| at201 | odd (extended) | `@201;` | U+E4C9 | U+FF489 | alias of @166: v2 shape |  |
| at203 | odd (extended) | `@203;` | U+E4CB | U+FF48B | v2 shape |  |
| at204 | odd (attested) | `@204;` | U+E4CC | U+FF48C | v2 shape |  |
| at206 | odd (attested) | `@206;` | U+E4CE | U+FF48E | alias of @243: v2 shape |  |
| at207 | odd (extended) | `@207;` | U+E4CF | U+FF48F | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at208 | odd (attested) | `@208;` | U+E4D0 | U+FF490 | v2 shape |  |
| at209 | odd (extended) | `@209;` | U+E4D1 | U+FF491 | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at210 | odd (extended) | `@210;` | U+E4D2 | U+FF492 | alias of @174: v2 shape |  |
| at211 | odd (extended) | `@211;` | U+E4D3 | U+FF493 | placeholder (untraced) |  |
| at212 | odd (extended) | `@212;` | U+E4D4 | U+FF494 | placeholder (untraced) |  |
| at213 | odd (extended) | `@213;` | U+E4D5 | U+FF495 | placeholder (untraced) |  |
| at214 | odd (extended) | `@214;` | U+E4D6 | U+FF496 | placeholder (untraced) |  |
| at216 | odd (extended) | `@216;` | U+E4D8 | U+FF498 | alias of @132: v2 shape |  |
| at231 | odd (extended) | `@231;` | U+E4E7 |  | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at232 | odd (extended) | `@232;` | U+E4E8 |  | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at233 | odd (extended) | `@233;` | U+E4E9 |  | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at234 | odd (extended) | `@234;` | U+E4EA |  | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at240 | odd (attested) | `@240;` | U+E4F0 |  | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at241 | odd (extended) | `@241;` | U+E4F1 |  | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at242 | odd (extended) | `@242;` | U+E4F2 |  | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at243 | odd (attested) | `@243;` | U+E4F3 |  | v2 shape |  |
| at244 | odd (extended) | `@244;` | U+E4F4 |  | v2 shape |  |
| at245 | odd (extended) | `@245;` | U+E4F5 |  | v2 shape |  |
| at246 | odd (attested) | `@246;` | U+E4F6 |  | v2 shape |  |
| at252 | odd (extended) | `@252;` | U+E4FC | U+FF49C | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at253 | odd (extended) | `@253;` | U+E4FD | U+FF49D | traced from its occurrence(s) (round 95, unverified until rated) |  |
| at254 | odd (extended) | `@254;` | U+E4FE | U+FF49E | traced from its occurrence(s) (round 95, unverified until rated) |  |
| p_flatbar | variant | `` | U+E500 |  | v2 shape |  |
| p_hook | variant | `` | U+E501 |  | v2 shape |  |
| f_flatbar | variant | `` | U+E502 |  | v3 unified master |  |
| f_hook | variant | `` | U+E503 |  | v2 shape; repaired by hand (the project owner) |  |
| t_flatbar | variant | `` | U+E504 |  | v2 shape |  |
| t_hook | variant | `` | U+E505 |  | v2 shape |  |
| p_mixed | variant | `` | U+E506 |  | v2 shape |  |
| starter.p | variant (paragraph starter) | `starter.p` (or `p` + `ss04`) | U+E50A |  | traced from MS 408 f77r.p1 (Hand 1: f20r.p2); marked as paragraph-starter `starter.p` |  |
| f57v_l_over_d | variant | `` | U+E507 |  | composite: f57v ring 'l' over d (hand-5 d, picked by the project owner as best (v3:VoynichWorkshop-Hand5:f57v_l_over_d)) |  |

## Review sheets

Specimen: `sheets/specimen.png` (alphabet, alternates, odd glyphs, f1r lines 1-5 and f54r line 11 in all six families). Per glyph: `sheets/master_vs_crops_*.png`; per scribe: `sheets/hand_comparison_*.png`; v2 vs v3: `sheets/v2_vs_v3_*.png`; glyphs to eye: `sheets/flagged_*.png` (81 entries, `flagged.json`); local vision-model second opinion: `local_model_review.json`, `sheets/local_model_flagged.png`.

## Prior art (checked 2026-11-22; used for coverage and encoding comparison only)

| Font | Author | Coverage | Encoding | Licence (as stated) | Source |
|---|---|---|---|---|---|
| EVA Hand 1 (EVA1.TTF, Type 1) | Gabriel Landini, 1998 | basic EVA letters + a 'splat' glyph; rare glyphs not stated | EVA ASCII / high ASCII | "free, but not public domain"; unmodified redistribution only, not in commercial packages | readme: as.up.krakow.pl/jvs/library/0-1-2007-08-28/EVA1.txt; listed at luc.devroye.org/fonts-30407.html |
| Voynich-EVAHandA / CurrierHandA (1997 package) | Landini | Hand A in EVA and Currier alphabets | EVA / Currier ASCII | same package terms (unverified) | luc.devroye.org/fonts-30407.html |
| Eva TTF (2025 update) and v101 TTF | Landini; Glen Claston (v101) | not stated | EVA / v101 ASCII | snippet only: "permitted for display on this web site, or for private use" (unverified; voynich.nu refused automated fetches) | voynich.nu/roadmap.html, voynich.nu/transcr.html |
| Voynich (fontlibrary.org) | after Claston's Voynich 101, UTF-8 update by W. Porquet | v101 | v101 | "Public Domain" (search snippet; page unreadable) | fontlibrary.org/en/font/voynich |
| Voynich Unicode / Voynich EVA / Voynich V101 / Fairfax EVA HD / Fairfax V101 HD | Rebecca Bettencourt, Kreative Software (mapping dated 2019-06-20) | superset of EVA and v101 | plane-15 PUA U+FF400-FF51F; EVA/V101 builds also at U+0020-00FF, U+F020-F0FF | no licence file in the repository | github.com/kreativekorp/voynich-unicode |
| Voynich Font (Regular / Etched / Hollow) | Megami Studios, 2008 | ~220 decorative glyphs (not a transcription font) | unknown | "Freeware, commercial use requires donation" | fontspace.com/voynich-font-f7143 |

No Unicode (L2), CSUR or UCSUR allocation for the Voynich script was found; the Kreative Korp plane-15 range is the only
published PUA mapping. None of these fonts states that its outlines were traced from the manuscript images; none
offers OpenType ligatures from typed EVA, stylistic alternates, per-scribe forms, or an open licence that allows
modification (Landini's terms forbid modified redistribution).

Built by `scripts95/951_masters.py`, `952_build_fonts.py`, `953_sheets.py`, `954_local_review.py`; report `scripts95/REPORT95_FONT_V3.md`.
