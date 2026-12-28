# Erdős #688 — L(n) = 3 for 233 ≤ n ≤ 238; first L(n) ≥ 5 in [239, 241]

Finite partial result. The asymptotic problem (estimate ε_n; is ε_n = o(1)?)
remains open. No prize is attached to #688 as far as we found.

Signed: David Balsa <davidbp87@gmail.com>. Publication consent: yes.
Produced with Muse (Meta) Spark 1.3. David authorised the work and did not
personally check the mathematics. No peer review.

## Definitions

For prime q ≤ n, say the primes in [q, n] *cover* [1, n] if one residue class
a_p mod p for each prime q ≤ p ≤ n covers every integer 1..n. Let

  L(n) = largest prime q such that the primes in [q, n] cover [1, n],

so that, reading ε_n as a supremum, ε_n = log L(n) / log n.

## New result in this package

- **No covering with q = 5 exists at n = 233.** Certificate:
  `certs/n233_q5.json` (branch-and-bound tree, 15,760 subtree nodes,
  15,095 LP-dual leaves; see Method).
- The primes in [5, n] are the same for 233 ≤ n ≤ 238 (next prime after 233
  is 239), and a covering of [1, n] for n > 233 would restrict to a covering
  of [1, 233]. Hence **no q = 5 covering exists for 233 ≤ n ≤ 238**.
- Explicit q = 3 coverings for 233 ≤ n ≤ 238 are in `witnesses.json`.
- Therefore **L(n) = 3 for 233 ≤ n ≤ 238**, i.e. ε_n = log 3 / log n there.

Combined with prior verified work (not new here, cited for context):

- L(n) = 3 for 180 ≤ n ≤ 229 and L(251) = 5 — Balsa, EPAD submission
  5g2wo9, verified 2026-12-24.
- L(230) = L(231) = L(232) = 3, L(n) = 5 for 241 ≤ n ≤ 247,
  L(n) ≤ 5 for 248 ≤ n ≤ 251 — rolottr, EPAD submission dxv5z2,
  verified 2026-12-25.
- Exact L(n) for 11 ≤ n ≤ 179 — Fernando Moreno Ruiz, EPAD submission
  vjsrpz, verified 2026-12-23; EPAD working report gives 11 ≤ n ≤ 70.

Hence the **first n with L(n) ≥ 5 lies in [239, 241]**, narrowing the
previously verified interval [233, 241] left by dxv5z2 (which had decided
230–232 and 241–247). This package does **not** decide n = 239, 240.
For 248 ≤ n ≤ 250 we add q = 3 witnesses (`witnesses.json`), so with
rolottr's L(n) ≤ 5 there, L(n) ∈ {3, 5}; exact values are not decided here.

Heuristic searches (simulated annealing, `sa688.cpp`, logs in `logs/`) found
no q = 5 covering at n = 238, 240, 250 (best uncovered 2, 1, 1 in 180 s
runs) while finding the known covering at n = 241; these are **not** proofs
and are not used in the claim.

## Method

Exact branch-and-bound (`bb688.py`, LP code in `lp_cover.py`, adapted from
the author's earlier #688 package erdos-688-exact-L-to-229): branch on the
smallest remaining prime, reflection symmetry x → n+1−x at the root
(residue representatives for p = 5), decomposed into 21 checkpointed
subtrees over (a_5, a_7). At each node the dual LP

  minimise Σ_p t_p − Σ_x w_x  s.t. Σ_x w_x = 1, w ≥ 0,
           t_p ≥ Σ_{x∈U, x≡a (mod p)} w_x for all remaining p, residues a

is solved (HiGHS via highspy; SciPy fallback). If the optimum is negative,
the weights are scaled to integers and checked exactly:
Σ_p max_a Σ_{x∈U, x≡a (mod p)} W_x < Σ_x W_x, which certifies that the
remaining primes cannot cover the uncovered set U. The full tree with these
integer certificates is `certs/n233_q5.json`. `bb3.py` is a depth-3 variant
used for exploratory work at n = 239 (not part of the claim).

## Verification (no LP solver needed)

- `verify.py` (stdlib only): checks the certificate tree in exact integer
  arithmetic — branch completeness, root reflection representatives, every
  LP leaf inequality, and the cover flag.
- `verify2.py` (stdlib only, second implementation, iterative): rechecks
  the same tree and all witnesses in `witnesses.json`.
- `negative_controls.py`: flipped cover flag, dropped branch child,
  shrunk/duplicated LP weights, perturbed witness residue, dropped witness
  prime — all must be rejected.
- `test_brute.py`: cross-checks the LP branch-and-bound decision against
  brute-force enumeration on small (n, q) (needs numpy + highspy or scipy).
- `run.sh`: runs verify.py, verify2.py, witnesses and negative controls.
- `SHA256SUMS`: hashes of all files in this package.

## Novelty check (2026-12-28, before computing and before publishing)

Searched EPAD submissions/report for #688 (vjsrpz, 5g2wo9, dxv5z2, e2ytdw),
OEIS (no sequence entry for L(n) found, so no terms/b-file/Links page to
inspect), Zenodo/DataCite, teorth/qed.bot, and December 2026 claims.
No decision of q = 5 covering at n = 233–240, and no exact L(248..250),
was located. A negative search is not proof of priority.

## Files

- `certs/n233_q5.json` — impossibility certificate, n = 233, q = 5.
- `witnesses.json` — q = 3 coverings, n = 233–240 and 248–250.
- `bb688.py`, `bb3.py`, `lp_cover.py`, `sa688.cpp` — search code.
- `verify.py`, `verify2.py`, `negative_controls.py`, `test_brute.py`, `run.sh`.
- `results.json`, `logs/`, `SUBMISSION.md`, `SHA256SUMS`.
