"""Pure, bidirectional preference alignment. Values use option indices."""

from math import sqrt

VERSION = "1.0"
CONFIG = {"minimum": 0.56, "coverage": 0.55}


def categorical(x, y):
    return float(x in y)


def scenario(x, y):
    return categorical(x, y)


def numerical(x, y, width=7):
    return max(0, 1 - abs(x - y) / width)


def ordinal(x, y):
    return numerical(x, y, 6)


def multiple(x, y):
    return len(set(x) & set(y)) / len(set(x) | set(y))


def interval(x, y, width):
    return numerical(x, max(y[0], min(x, y[-1])), width)


def complementary(x, y):
    return categorical(x, y)


def feature(kind, p, x):
    y = p["accept"] or p["value"]
    if kind in ("scale", "number"):
        c = interval(x[0], y, 6 if kind == "scale" else 7)
    elif kind == "multi":
        c = multiple(x, y)
    elif kind == "rank":
        c = sum(i == j for i, j in zip(x, y)) / len(y)
    elif kind == "scenario":
        c = scenario(x[0], y)
    else:
        c = complementary(x[0], y)
    if p["mode"] == "DEAL_BREAKER":
        return None if (c > 0 if kind == "multi" else c == 1) else 1.0
    if p["mode"] == "MUST_HAVE" and (
        not set(y) <= set(x) if kind == "multi" else c < 1
    ):
        return None
    return c


def eligible(a, b):
    return all(
        x["age"] >= 18
        and x["lo"] <= y["age"] <= x["hi"]
        and not x["paused"]
        and x.get("active", True)
        and (not x["local"] or x["city"].casefold() == y["city"].casefold())
        and x["goal"] == y["goal"]
        and x["seek"] in ("Any", y["gender"])
        for x, y in [(a, b), (b, a)]
    )


def direction(a, b, qs, weights):
    totals = [[0.0, 0.0] for _ in weights]
    n = known = 0
    for q in qs:
        if q["kind"] == "text":
            continue
        p = a.get(q["id"])
        other = b.get(q["id"])
        if not q["sensitive"] or p:
            n += 1
        if not p:
            continue
        w = p["importance"] * (0.5 if p["mode"] == "FLEXIBLE" else 1)
        row = totals[q["group"]]
        row[1] += w
        if not other:
            if p["mode"] in ("MUST_HAVE", "DEAL_BREAKER"):
                return
            continue
        known += 1
        c = feature(q["kind"], p, other["value"])
        if c is None:
            return
        row[0] += w * c
    cats = [s / w if w else None for s, w in totals]
    denom = sum(w for w, c in zip(weights, cats) if c is not None)
    return (
        sum(w * (c or 0) for w, c in zip(weights, cats)) / (denom or 1),
        cats,
        known / max(n, 1) if denom else 0,
    )


def compare(a, b, qs, weights, config=CONFIG):
    left = direction(a, b, qs, weights)
    right = direction(b, a, qs, weights)
    if not left or not right:
        return {"status": "excluded"}
    x, u, l = left
    y, v, r = right
    if min(l, r) < config["coverage"]:
        return {"status": "insufficient"}
    if min(x, y) < config["minimum"]:
        return {"status": "below"}
    cats = [
        round(100 * sqrt(i * j)) if i is not None and j is not None else None
        for i, j in zip(u, v)
    ]
    order = sorted(
        (i for i, c in enumerate(cats) if c is not None), key=lambda i: -cats[i]
    )
    return dict(
        status="ok",
        version=VERSION,
        score=round(100 * sqrt(x * y), 1),
        categories=cats,
        coverage=round(100 * min(l, r)),
        strengths=[i for i in order if cats[i] >= 60][:5],
        topics=order[-2:],
        differences=[i for i in order if cats[i] < 70],
    )


def rank(rows):
    return sorted(rows, key=lambda r: (-r["score"], r["id"]))
