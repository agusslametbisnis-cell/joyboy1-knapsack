#!/usr/bin/env python3
"""0/1 Knapsack Blitz — fastest exact solver (Akun 1 / @joyboy1).

Reads the single batch file from the input directory and writes T
answers, one per case, to the output directory. The directories come
from MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR when the grader sets them
(its process driver hands the mounts over as environment variables),
and fall back to /input and /output (the mounts themselves in a
container). Standard input is closed and standard output is not read,
so all I/O is through those files.

Per case the solver picks the fastest exact method for the bound the
case meets: a DP over capacity when n*W is small, a DP over value when
n*total_value is small, meet in the middle when n <= 30, or a plain sum
when every usable item fits. Items heavier than W and items of value 0
never change an answer, so they are dropped first. The program is fully
deterministic: the same input always gives the same output.

Standard library only. No network, no threads, no randomness.
"""

import os
from bisect import bisect_right

INF = 10 ** 19


def cap_dp(items, W):
    """Max value with total weight at most W, DP over capacity.

    dp[c] is the best value with weight at most c. For each item the
    update reads the pre-item table, so an item is never taken twice.
    Small W uses a tight reversed loop; large W uses a list
    comprehension, which is faster per cell there.
    """
    dp = [0] * (W + 1)
    if W < 400:
        for w, v in items:
            d = dp
            for c in range(W, w - 1, -1):
                nv = d[c - w] + v
                if nv > d[c]:
                    d[c] = nv
    else:
        for w, v in items:
            dp[w:] = [max(a, b + v) for a, b in zip(dp[w:], dp)]
    return dp[W]


def val_dp(items, W, V):
    """Max value with total weight at most W, DP over value.

    dp[v] is the least weight reaching total value v (INF if unreachable).
    The answer is the largest v whose least weight fits in W.
    """
    dp = [INF] * (V + 1)
    dp[0] = 0
    if V < 400:
        for w, v in items:
            d = dp
            for c in range(V, v - 1, -1):
                nw = d[c - v] + w
                if nw < d[c]:
                    d[c] = nw
    else:
        for w, v in items:
            dp[v:] = [a if a <= b + w else b + w for a, b in zip(dp[v:], dp)]
    for c in range(V, -1, -1):
        if dp[c] <= W:
            return c
    return 0


def meet_in_the_middle(items, W):
    """Exact meet in the middle for n <= 30.

    Enumerate both halves, keep the left half's nondominated
    (weight, value) pairs sorted by weight, then binary-search the
    best left partner for every right subset.
    """
    n = len(items)
    half = n // 2
    left = [(0, 0)]
    for w, v in items[:half]:
        left += [(lw + w, lv + v) for lw, lv in left if lw + w <= W]
    left.sort()
    lw_list = []
    lv_list = []
    best = -1
    for lw, lv in left:
        if lv > best:
            best = lv
            lw_list.append(lw)
            lv_list.append(lv)
    ans = 0
    right = [(0, 0)]
    for w, v in items[half:]:
        right += [(rw + w, rv + v) for rw, rv in right if rw + w <= W]
    # Prune the right half the same way: a right subset that is heavier
    # and no more valuable than another can never win, so the binary
    # search below only walks the nondominated right pairs.
    right.sort()
    rw_list = []
    rv_list = []
    best = -1
    for rw, rv in right:
        if rv > best:
            best = rv
            rw_list.append(rw)
            rv_list.append(rv)
    for rw, rv in zip(rw_list, rv_list):
        i = bisect_right(lw_list, W - rw) - 1
        if i >= 0:
            tot = rv + lv_list[i]
            if tot > ans:
                ans = tot
    return ans


def pareto_dp(items, W):
    """Fallback: keep the list of (weight, value) pairs no other beats.

    Built item by item; exact, but used only if no bound applies,
    which the bounty guarantees never happens.
    """
    states = [(0, 0)]
    for w, v in items:
        new = [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
        merged = sorted(states + new)
        pruned = []
        best = -1
        for mw, mv in merged:
            if mv > best:
                best = mv
                pruned.append((mw, mv))
        states = pruned
    return states[-1][1] if states else 0


def solve_case(items, W):
    """One case: largest total value of a subset weighing at most W."""
    usable = []
    total_w = 0
    total_v = 0
    for w, v in items:
        if w <= W and v > 0:
            usable.append((w, v))
            total_w += w
            total_v += v
    n = len(usable)
    if n == 0 or W == 0:
        return 0
    if total_w <= W:
        return total_v
    # Estimated cost of each exact method; only feasible ones compete.
    cap_cost = n * W if n * W <= 2_000_000 else None
    val_cost = n * total_v if n * total_v <= 2_000_000 else None
    mitm_cost = (1 << (n // 2 + 1)) * 4 if n <= 30 else None
    best = None
    best_cost = None
    for cost, method in ((cap_cost, 0), (val_cost, 1), (mitm_cost, 2)):
        if cost is not None and (best_cost is None or cost < best_cost):
            best_cost = cost
            best = method
    if best == 0:
        return cap_dp(usable, W)
    if best == 1:
        return val_dp(usable, W, total_v)
    if best == 2:
        return meet_in_the_middle(usable, W)
    return pareto_dp(usable, W)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    name = names[0]
    case_id = name[:-3]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    it = iter(map(int, data.split()))
    T = next(it)
    answers = []
    for _ in range(T):
        N = next(it)
        W = next(it)
        items = [(next(it), next(it)) for _ in range(N)]
        answers.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w",
              encoding="utf-8", newline="") as f:
        f.write("\n".join(answers))
        f.write("\n")


if __name__ == "__main__":
    main()
