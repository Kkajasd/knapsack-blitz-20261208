"""Exact 0/1 knapsack solver — entry for make.fun
"0/1 Knapsack Blitz: Fastest Solver Wins".

Reads one batch of cases from /input/<id>.in (the only file in /input)
and writes one answer line per case to /output/<id>.out.
Falls back to stdin/stdout when /input is absent (local testing only).

Per case the solver picks the cheapest exact method the case admits:
  * every usable item fits -> sum of values
  * Pareto-frontier (nondominated weight/value pairs) when it projects
    cheaper than the DP (work-budget abort otherwise), for n <= 2000
  * meet in the middle for n <= 34
  * DP over capacities (list-comprehension slices) when n * W is smaller
  * DP over values otherwise
A frontier that grows past its cap aborts to the DP / MITM fallback,
so the worst case stays inside the DP bounds the rules guarantee.
Standard library only, deterministic, no network.
"""

import os
import sys
from bisect import bisect_right

FRONTIER_CAP = 4096


def frontier(items, W, dp_cells=None):
    """Exact solver over nondominated (weight, value) pairs.

    Pareto entries are (weight, -value), sorted by weight ascending and
    value descending, so a pair is kept only when its value beats every
    lighter-or-equal pair seen so far. Returns None if the frontier
    grows past FRONTIER_CAP, or (when dp_cells is given) if the work
    spent projects past a fifth of the DP cell count -- the DP is then
    cheaper, so the caller falls back to it.
    """
    pareto = [(0, 0)]
    n = len(items)
    work = 0
    for i, (wt, v) in enumerate(items):
        cand = [(w + wt, nv - v) for w, nv in pareto if w + wt <= W]
        if not cand:
            continue
        merged = sorted(pareto + cand)
        work += len(merged)
        new = []
        best = 1  # smallest -value seen; keep only strictly larger values
        for w, nv in merged:
            if nv < best:
                new.append((w, nv))
                best = nv
        pareto = new
        if len(pareto) > FRONTIER_CAP:
            return None
        if dp_cells is not None and i >= 8 and (i & 7) == 0:
            # projected total frontier work vs DP cells (a frontier
            # element costs ~5x a DP cell); abort when DP is cheaper
            if work * n // (i + 1) > dp_cells // 5:
                return None
    return -pareto[-1][1]


def dp_weight(items, W):
    """0/1 DP over capacities; dp[w] = best value with weight exactly <= w."""
    dp = [0] * (W + 1)
    for wt, v in items:
        hi = W + 1 - wt
        dp[wt:] = [a if a >= b + v else b + v
                   for a, b in zip(dp[wt:], dp[:hi])]
    return dp[W]


def dp_value(items, W, V):
    """0/1 DP over values; dp[x] = min weight achieving value exactly x."""
    INF = 1 << 62
    dp = [INF] * (V + 1)
    dp[0] = 0
    for wt, v in items:
        dp[v:] = [a if a <= b else b
                  for a, b in zip(dp[v:], map(wt.__add__, dp[:V + 1 - v]))]
    for x in range(V, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def mitm(items, W):
    """Meet in the middle: split, enumerate subset sums, binary search."""
    n = len(items)
    half = n // 2

    def subsets(part):
        sums = [(0, 0)]
        for wt, v in part:
            sums += [(w + wt, val + v) for w, val in sums if w + wt <= W]
        return sums

    left = subsets(items[:half])
    right = subsets(items[half:])
    right.sort()
    bw = []
    bv = []
    best = -1
    for w, v in right:
        if v > best:
            bw.append(w)
            bv.append(v)
            best = v
    ans = 0
    for w, v in left:
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            t = v + bv[i]
            if t > ans:
                ans = t
    return ans


def solve_case(items, W):
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(usable)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    dp_cells = n * (W + 1 if W < total_v else total_v + 1)
    if n <= 2000:
        r = frontier(usable, W, dp_cells)
        if r is not None:
            return r
    if n <= 34:
        return mitm(usable, W)
    if W < total_v:
        if W + 1 <= 20000000:
            return dp_weight(usable, W)
    elif total_v + 1 <= 20000000:
        return dp_value(usable, W, total_v)
    # Last resort (outside the rules' bounds): uncapped frontier.
    r = frontier(usable, W)
    if r is not None:
        return r
    return dp_weight(usable, W) if W < total_v else dp_value(usable, W, total_v)


def main():
    inpath = None
    outpath = None
    try:
        names = sorted(os.listdir("/input"))
    except OSError:
        names = []
    if names:
        name = names[0]
        inpath = "/input/" + name
        outname = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        outpath = "/output/" + outname
        try:
            os.makedirs("/output", exist_ok=True)
        except OSError:
            pass
        with open(inpath, "rb") as f:
            data = f.read()
    else:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    if not nums:
        return
    t = nums[0]
    idx = 1
    answers = []
    for _ in range(t):
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            items.append((nums[idx], nums[idx + 1]))
            idx += 2
        answers.append(str(solve_case(items, W)))
    out = "\n".join(answers) + "\n"
    if outpath is not None:
        with open(outpath, "w") as f:
            f.write(out)
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
