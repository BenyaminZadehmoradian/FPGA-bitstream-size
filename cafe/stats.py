"""Small statistics toolkit (standard library only) used by the evaluation.

Every test here is checked against scipy in cafe/tests/test_stats.py.
"""
import itertools
import math


def mean(v):
    return sum(v) / len(v)


def sd(v):
    if len(v) < 2:
        return 0.0
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def pearson(x, y):
    n = len(x)
    if n < 3:
        return None
    mx, my = mean(x), mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0 or syy == 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sxx * syy)


def ranks(v):
    """Average ranks (1-based), ties share the mean rank."""
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    return pearson(ranks(x), ranks(y)) if len(x) >= 3 else None


def _tcdf(t, df):
    """Student t CDF (regularised incomplete beta, continued fraction)."""
    x = df / (df + t * t)
    a_, b_ = df / 2.0, 0.5

    def cf(x, a, b):
        tiny = 1e-300
        c, d = 1.0, 1.0 - (a + b) * x / (a + 1)
        d = 1 / (d if abs(d) > tiny else tiny)
        h = d
        for m in range(1, 300):
            for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                        -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
                d = 1 + num * d
                d = 1 / (d if abs(d) > tiny else tiny)
                c = 1 + num / (c if abs(c) > tiny else tiny)
                h *= d * c
        return h

    if not 0 < x < 1:
        ib = 1.0 if x >= 1 else 0.0
    else:
        lb = math.lgamma(a_ + b_) - math.lgamma(a_) - math.lgamma(b_) + a_ * math.log(x) + b_ * math.log(1 - x)
        if x < (a_ + 1) / (a_ + b_ + 2):
            ib = math.exp(lb) * cf(x, a_, b_) / a_
        else:
            ib = 1 - math.exp(lb) * cf(1 - x, b_, a_) / b_
    return 1 - ib / 2 if t > 0 else ib / 2


def welch(x, y):
    """Two-sided Welch t-test; returns (t, df, p) or (None, None, None)."""
    nx, ny = len(x), len(y)
    if nx < 2 or ny < 2:
        return None, None, None
    vx, vy = sd(x) ** 2, sd(y) ** 2
    se = math.sqrt(vx / nx + vy / ny)
    if se == 0:
        return None, None, None
    t = (mean(x) - mean(y)) / se
    df = (vx / nx + vy / ny) ** 2 / ((vx / nx) ** 2 / (nx - 1) + (vy / ny) ** 2 / (ny - 1))
    return t, df, 2 * (1 - _tcdf(abs(t), df))


def permutation_test(x, y, max_exact=200000):
    """Exact two-sided permutation test of the difference of means (no normality
    assumption; with 5 vs 5 runs the smallest possible p is 2/252 = 0.0079)."""
    pooled = list(x) + list(y)
    n, nx = len(pooled), len(x)
    if nx == 0 or len(y) == 0:
        return None
    obs = abs(mean(x) - mean(y))
    total = sum(pooled)
    if math.comb(n, nx) > max_exact:
        return None
    hit = cnt = 0
    for idx in itertools.combinations(range(n), nx):
        sx = sum(pooled[i] for i in idx)
        d = abs(sx / nx - (total - sx) / (n - nx))
        hit += d >= obs - 1e-9 * max(1.0, obs)
        cnt += 1
    return hit / cnt


def wilcoxon_signed_rank(d):
    """Two-sided Wilcoxon signed-rank test of paired differences d (zeros dropped).
    Exact for n <= 25, normal approximation (with tie correction) above."""
    d = [v for v in d if v != 0]
    n = len(d)
    if n == 0:
        return None, None
    r = ranks([abs(v) for v in d])
    w_plus = sum(rk for rk, v in zip(r, d) if v > 0)
    w = min(w_plus, n * (n + 1) / 2 - w_plus)
    if n <= 25 and all(float(x).is_integer() for x in r):
        # distribution of W+ by dynamic programming over integer ranks
        counts = {0: 1}
        for rk in r:
            nxt = dict(counts)
            for s, c in counts.items():
                nxt[s + int(rk)] = nxt.get(s + int(rk), 0) + c
            counts = nxt
        tot = 2 ** n
        p = 2 * sum(c for s, c in counts.items() if s <= w) / tot
        return w_plus, min(1.0, p)
    mu = n * (n + 1) / 4
    ties = {}
    for x in r:
        ties[x] = ties.get(x, 0) + 1
    var = n * (n + 1) * (2 * n + 1) / 24 - sum(t ** 3 - t for t in ties.values()) / 48
    z = (w_plus - mu) / math.sqrt(var)
    p = math.erfc(abs(z) / math.sqrt(2))
    return w_plus, p


def holm(pvals):
    """Holm-Bonferroni adjusted p-values (None stays None)."""
    idx = [i for i, p in enumerate(pvals) if p is not None]
    m = len(idx)
    order = sorted(idx, key=lambda i: pvals[i])
    adj = [None] * len(pvals)
    run = 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (m - k) * pvals[i]))
        adj[i] = run
    return adj
