from copy import deepcopy
import pytest
from app.matching import compare, direction, eligible, feature, rank
from app.catalog import catalog
from app.seed import generate

qs = catalog()
w = [1] * 10
(p, a), (q, b) = list(generate(42, 2, qs))


def test_symmetry():
    assert len(qs) == 80
    for _, x in generate(3, 20, qs):
        m = compare(a, x, qs, w)
        assert m == compare(x, a, qs, w)
        if m["status"] == "ok":
            assert 0 <= m["score"] <= 100
    assert compare(a, a, qs, w)["score"] == 100


def test_direction():
    x = deepcopy(a)
    x["00"].update(value=[1], accept=[1, 7])
    assert direction(x, a, qs, w)[0] == 1 > direction(a, x, qs, w)[0]
    assert compare(a, x, qs, w)["score"] == round(
        100 * direction(a, x, qs, w)[0] ** 0.5, 1
    )


@pytest.mark.parametrize(
    "mode,val",
    [
        ("MUST_HAVE", [1]),
        ("DEAL_BREAKER", [5]),
        ("MUST_HAVE", None),
        ("DEAL_BREAKER", None),
    ],
)
def test_filters(mode, val):
    x = deepcopy(a)
    y = deepcopy(a)
    x["00"]["mode"] = mode
    if val:
        y["00"]["value"] = val
    else:
        del y["00"]
    assert (
        compare(y, x, qs, w)["status"] == compare(x, y, qs, w)["status"] == "excluded"
    )


def test_absent():
    assert compare(a, {}, qs, w)["status"] == "insufficient"
    assert compare(a, a, qs, [0] * 10)["status"] == "insufficient"


def test_ranking():
    assert [
        x["id"] for x in rank([dict(id=i, score=n) for i, n in enumerate([80, 92, 80])])
    ] == [1, 0, 2]


@pytest.mark.parametrize(
    "changes",
    [
        dict(age=17),
        dict(local=True, city="Berlin"),
        dict(paused=True),
        dict(active=False),
        dict(seek="Woman"),
        dict(goal="Marriage"),
        dict(lo=40),
    ],
)
def test_eligibility(changes):
    assert eligible(p, q)
    assert not eligible(p, q | changes)
    assert not eligible(q | changes, p)
