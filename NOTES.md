# NOTES — RLE Decoder

## Round 1: approach, complexity, candidates

Task: read one line of `letter+count` pairs, output the decoded letters + LF.
Input is bytes on disk; output must be byte-exact.

Approach: single pass, no regex needed for correctness. Read file once into
bytes, strip the single trailing LF, walk it once, multiply precomputed
single-letter bytes objects, join, write with trailing LF.

Complexity: O(pairs + decoded_len) time, O(decoded_len) output memory
(unavoidable; output is up to 1,000,000 bytes).

Candidates to benchmark:
1. `manual` — hand scan: for each byte, if it's a letter (>=97) record it, else
   accumulate the run of digits and `int()` the slice; append `SINGLE[letter] * count`.
2. `regex` — `re.findall(rb'([a-z])([0-9]+)', data)` then `b''.join(c * int(n) ...)`.
3. `manual-manualcount` — same as 1 but build the count by `n = n*10 + d` in pure
   Python instead of `int(slice)` (avoids slice alloc; may lose to C `int`).

Build tricks used throughout: precompute `SINGLE = [bytes([i]) for i in range(256)]`
so `SINGLE[c] * count` needs no per-letter bytes construction; accumulate into a
`list` and `b''.join` once.

Startup/import cost: keep imports minimal (`os`, plus `re` only for candidate 2).

## Round 2: benchmark results

Near-cap shapes, in-spec (decoded length <= 1,000,000), best-of-7 wall time (s):

| shape      | manual (int slice) | manual_count (n*10+d) | regex findall |
|------------|--------------------|-----------------------|---------------|
| avg10 (100k pairs, cnt 1..19, ~1.0M out) | 0.0390 | **0.0204** | 0.0446 |
| few_huge (1 cnt 500k + 500k singles, ~1.0M out) | 0.1700 | **0.0814** | 0.2048 |
| small (100k pairs, cnt 1..2, ~150k out) | 0.0310 | **0.0127** | 0.0369 |

Winner: `manual_count` — single byte-loop with pure-Python digit accumulation
(`n = n*10 + b - 48`), no slice allocation and no `int(slice)`; beats the C `int()`
path because the slice+int overhead is larger than the arithmetic, and beats regex
because `re.findall` allocates all pair objects up front. Largest wins are on the
few-huge and avg10 shapes.

## Round 3: final

main.py rewritten in full with the winning `manual_count` approach (hand-written):
single `for b in data` loop, `SINGLE[letter] * n` accumulation into `parts`, one
`b"".join`, trailing LF appended. Keeps MAKEFUN_INPUT/OUTPUT override and `/input`
discovery exactly as before. Imports: only `os`.

verify.py re-run: correctness OK on 55 cases (incl. repeated adjacent letters,
count 1, count 1000000, 100k pairs). Final best-of-5 on verify.py's near-cap case
(100k pairs, ~2.0M output — actually slightly over the 1M spec cap but runs as the
sanity harness's own case): 0.0477 s. On in-spec near-cap shapes (bench.py) the
same code measured 0.0127–0.0814 s depending on count distribution.
