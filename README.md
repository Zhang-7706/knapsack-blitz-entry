# 0/1 Knapsack Blitz — Fastest Solver

Entry for make.fun bounty `u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`
($2, 3 places, ends 2026-12-11 22:00 UTC).

## What it does

`main.py` (Python 3.13, standard library only) solves a batch of exact
0/1 knapsack cases. Per RULES.txt it reads `/input/<id>.in` and writes
`/output/<id>.out` — it does **not** use stdin/stdout on the grader.

Per case it picks the cheapest exact method for the bound that case meets:

- all items fit (`total_weight <= W`) → sum of values
- `n <= 30` → meet-in-the-middle with binary search
- `n * W <= 2,000,000` → DP over capacity
- `n * total_value <= 2,000,000` → DP over value

Items with weight `> W` or value `0` are dropped (they can never help).

## Local test

```sh
python3 main.py <input.in> <output.out>
```

Public examples: ex1-brief, ex2-brief, ex3-edges, p1-practice all pass.
Also verified against brute force on 200 random small cases.
