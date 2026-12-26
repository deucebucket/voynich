# Glossary

**EVA.** European Voynich Alphabet, a transliteration convention that maps each Voynich glyph to Latin
letters (e.g. `daiin`, `qokeedy`). Multi-letter glyphs (`ch`, `sh`, `cth`, `ckh`, `qo`, ...) are joined by a
greedy longest match before glyph-level statistics are computed.

**ZL transliteration.** The Zandbergen-Landini EVA transliteration (ZL3b), the text all text rounds use.

**Currier A / B.** Two statistical "languages" (dialects of spelling and word frequency) that Prescott
Currier distinguished in the 1970s; most pages are labelled A or B.

**Hand.** Scribal hand attribution of a page (Lisa Fagin Davis's five-hand analysis is used in later rounds).

**Gallows.** The tall glyphs EVA `k`, `t`, `p`, `f` (and their "bench" variants `ckh`, `cth`, `cph`, `cfh`).

**Running text.** Paragraph text, excluding labels, circular and radial text (`voynich_running` in lib10).

**Control.** The same statistic computed on a text of known nature under identical processing: Latin
(Bede, Caesar), Italian (Dante, Decameron), substitution-enciphered Latin, a Timm-style generated
imitation (self-citation generator), and a shuffled Voynich.

**Positive control.** A version of a control in which the effect the test looks for is planted (a cipher,
an interleaving, a transform). If the test cannot detect it, the test is blind and its result on the
Voynich is not interpretable.

**Own-shuffle null.** The distribution of the statistic when the Voynich tokens are shuffled within a unit
(line, page) over many seeds; reported as mean, sd, z and ratio (observed / null mean).

**Saturated metric.** A metric whose null already sits at its maximum or minimum, so it cannot
distinguish anything (neighbour diversity was one).

**Prereg (preregistration).** The file that fixes the pass/fail criteria before the evaluation is run.
**Addendum**: a dated, later change to a prereg, made before the affected evaluation.

**Verdict token.** The upper-case result word a prereg defines (e.g. `HOLDS`, `REJECTED`, `BLIND`,
`P_STEP_NOT_SHOWN`), quoted by the ledger.

**Grade.** The ledger's assessment of a round: Holds, Partial Support, Not interpretable.

**Null strength.** STRONG, WEAK, MIXED or N/A: how much the round's null or positive control could have
detected, with the basis stated.

**Round key.** The identifier of a round: a number (`171`), a sub-round (`10b`, `160c`, `105b`), or a wave
proposal (`z`, `aa`, `ae3`). Contributed rounds: `c001`, `c002`, ...

**Corpus version 10b.** The corrected round-10 corpora (`data10/corpora10b.json`), the default for new work.

**Certified / not certified.** A candidate pattern is "not certified" until it survives its shuffle control
and positive control as preregistered. Certified means only that: a distributional fact, never a meaning.

**Agents and models.** Most scripts and reports were written by AI agents working for the project owner. The
names in the research files are agent or model names, not people: "Carl" (the orchestrating agent that relayed
the owner's requests and ran early rounds), "Kimi", "Codex", "OpenCode" (agent sessions; pronouns such as
"her script" refer to the agent), "Gemini" and "Fable" (models used for independent second looks and reviews),
"Sonnet"/"Opus" (Claude models used for blinded checks and reviews), and "Bonsai" (a small local model used for
some OCR and image checks).
