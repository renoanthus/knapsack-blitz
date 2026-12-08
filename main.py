"""Exact 0/1 knapsack, case by case picking the cheapest exact method a case's bounds allow.

Reads /input/<id>.in, writes /output/<id>.out (stdin -> stdout when /input is absent).
  - every usable item fits together       -> sum of values
  - n x W small                           -> DP over capacity (best value per weight)
  - n x total value small                 -> DP over value (least weight per value)
  - n <= 30 (or so)                       -> meet in the middle over two halves
DP rows are updated with map() over list slices so the inner loop runs in C.
"""
import os
import sys
from bisect import bisect_right


def by_capacity(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        tail = list(map(max, dp[w:], map(v.__add__, dp[:W + 1 - w])))
        dp[w:] = tail
    return dp[W]


def by_value(items, W):
    V = sum(v for _, v in items)
    INF = W + 1
    dp = [0] + [INF] * V
    top = 0
    for w, v in items:
        top += v
        seg = dp[:top - v + 1]
        dp[v:top + 1] = list(map(min, dp[v:top + 1], map(w.__add__, seg)))
    for val in range(V, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def subsets(items):
    # Weights and values of every subset, as two parallel lists built with C-level map().
    ws = [0]
    vs = [0]
    for w, v in items:
        ws += list(map(w.__add__, ws))
        vs += list(map(v.__add__, vs))
    return ws, vs


def meet_in_middle(items, W):
    h = len(items) // 2
    lw, lv = subsets(items[:h])
    rw, rv = subsets(items[h:])
    # Right half: keep the Pareto frontier (weight up, value strictly up) of subsets that fit.
    order = sorted(range(len(rw)), key=rw.__getitem__)
    fw = []
    fv = []
    m = -1
    for i in order:
        w = rw[i]
        if w > W:
            break
        if rv[i] > m:
            m = rv[i]
            fw.append(w)
            fv.append(m)
    ans = 0
    for a, b in zip(lw, lv):
        if a <= W:
            s = b + fv[bisect_right(fw, W - a) - 1]
            if s > ans:
                ans = s
    return ans


def solve(items, W):
    items = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(items)
    if n == 0:
        return 0
    if sum(w for w, _ in items) <= W:
        return sum(v for _, v in items)
    V = sum(v for _, v in items)
    cost_w = n * W
    cost_v = n * V
    cost_m = (1 << ((n + 1) // 2)) * (n + 8) if n <= 40 else 1 << 62
    best = min(cost_w, cost_v, cost_m)
    if best == cost_m:
        return meet_in_middle(items, W)
    if best == cost_v:
        return by_value(items, W)
    return by_capacity(items, W)


def run(data):
    it = map(int, data.split())
    T = next(it)
    out = []
    for _ in range(T):
        n = next(it)
        W = next(it)
        items = [(next(it), next(it)) for _ in range(n)]
        out.append(str(solve(items, W)))
    return '\n'.join(out) + '\n'


def main():
    if os.path.isdir('/input'):
        os.makedirs('/output', exist_ok=True)
        for name in os.listdir('/input'):
            if name.endswith('.in'):
                with open(os.path.join('/input', name), 'rb') as f:
                    res = run(f.read())
                with open(os.path.join('/output', name[:-3] + '.out'), 'w') as f:
                    f.write(res)
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


main()
