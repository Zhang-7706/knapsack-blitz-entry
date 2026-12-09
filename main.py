import sys
import os
from bisect import bisect_right

# 0/1 Knapsack Blitz - exact solver, file-based I/O per RULES.txt
# Reads /input/<id>.in, writes /output/<id>.out. Falls back to argv / stdin for local testing.
# Per case picks the cheapest exact method among the four guaranteed bounds:
#  DP over capacity (n*W <= 2e6), DP over value (n*total_value <= 2e6),
#  meet-in-the-middle (n <= 30), all-fit (total_weight <= W).

def solve_one(n, W, items):
    # items: list of (w, v), already filtered w <= W and v > 0
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v

    # NOTE: do NOT prune "dominated" items (w smaller and v larger).
    # A dominated item can still be optimal together with its dominator,
    # e.g. (4,40) + (6,30) = 70 at W=10. Only w>W and v<=0 are safe to drop,
    # and those were already filtered by the caller.

    # Meet in the middle for small n
    if n <= 30:
        return mitm(items, W)

    cost_w = n * W if W <= 2000000 else 10**30
    cost_v = n * total_v if total_v <= 2000000 else 10**30
    # DP over capacity if cheaper (or only feasible), else DP over value
    if cost_w <= cost_v:
        return dp_capacity(items, W, n)
    else:
        return dp_value(items, W, total_v, n)


def dp_capacity(items, W, n):
    dp = [0] * (W + 1)
    # local binding for speed
    for wi, vi in items:
        # reversed loop; range with step -1
        # manual loop is fastest in CPython for this shape
        upper = W
        # dp[cap] = max(dp[cap], dp[cap-wi] + vi)
        for cap in range(upper, wi - 1, -1):
            nv = dp[cap - wi] + vi
            if nv > dp[cap]:
                dp[cap] = nv
    return dp[W]


def dp_value(items, W, total_v, n):
    INF = 10**30
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wi, vi in items:
        # reversed over value
        for v in range(total_v, vi - 1, -1):
            nw = dp[v - vi] + wi
            if nw < dp[v]:
                dp[v] = nw
    # largest v with weight <= W
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def mitm(items, W):
    n = len(items)
    n1 = n // 2
    left = items[:n1]
    right = items[n1:]

    # all subsets of left, pruned by weight
    subs_l = [(0, 0)]
    for w, v in left:
        # extend; list comp is faster than explicit append loop
        subs_l += [(sw + w, sv + v) for sw, sv in subs_l if sw + w <= W]

    subs_r = [(0, 0)]
    for w, v in right:
        subs_r += [(sw + w, sv + v) for sw, sv in subs_r if sw + w <= W]

    # prune right: sort by weight, keep max value prefix, drop dominated
    subs_r.sort()
    weights = []
    best_vals = []
    best = -1
    for w, v in subs_r:
        if v > best:
            weights.append(w)
            best_vals.append(v)
            best = v
    ans = 0
    for w1, v1 in subs_l:
        rem = W - w1
        i = bisect_right(weights, rem) - 1
        if i >= 0:
            tot = v1 + best_vals[i]
            if tot > ans:
                ans = tot
    return ans


def main():
    # Determine input/output paths
    in_path = None
    out_path = None
    if len(sys.argv) >= 3:
        in_path = sys.argv[1]
        out_path = sys.argv[2]
    elif len(sys.argv) == 2:
        in_path = sys.argv[1]
        out_path = None
    else:
        # file mode per RULES.txt
        try:
            if os.path.isdir('/input'):
                names = [f for f in os.listdir('/input') if f.endswith('.in')]
                if names:
                    names.sort()
                    fname = names[0]
                    in_path = os.path.join('/input', fname)
                    stem = fname[:-3]  # strip .in
                    os.makedirs('/output', exist_ok=True)
                    out_path = os.path.join('/output', stem + '.out')
        except Exception:
            in_path = None

    if in_path is not None:
        with open(in_path, 'rb') as f:
            data = f.read()
    else:
        data = sys.stdin.buffer.read()

    if not data:
        out = b''
        if out_path:
            with open(out_path, 'wb') as f:
                f.write(out)
        else:
            sys.stdout.buffer.write(out)
        return

    nums = list(map(int, data.split()))
    # nums: T, then per case N W, then N pairs
    idx = 0
    t = nums[0]
    idx = 1
    out_lines = []
    for _ in range(t):
        if idx + 1 >= len(nums):
            break
        n_in = nums[idx]; W = nums[idx + 1]; idx += 2
        items = []
        # fast local loop
        for _i in range(n_in):
            if idx + 1 >= len(nums):
                break
            w = nums[idx]; v = nums[idx + 1]; idx += 2
            if w <= W and v > 0:
                items.append((w, v))
        out_lines.append(str(solve_one(len(items), W, items)))

    out = ('\n'.join(out_lines) + ('\n' if out_lines else '')).encode()
    if out_path:
        with open(out_path, 'wb') as f:
            f.write(out)
    else:
        sys.stdout.buffer.write(out)


if __name__ == '__main__':
    main()
