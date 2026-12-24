import json
from pathlib import Path

import pytest

from fjell_schema import Invalid, domain, identity, item, key, parent, patch, project, snapshot


def load(name):
    return json.loads((Path(__file__).parents[1] / "fixtures" / (name + ".json")).read_text())


@pytest.mark.parametrize("v", load("cases"), ids=lambda v: v["name"])
def test_case(v):
    d = load(v["fixture"])
    rows = load(v["fixture"] + "-items")
    target = d if v["op"] == "domain" else rows
    if v["path"]:
        sub = target
        for k in v["path"][:-1]:
            sub = sub[k]
        sub[v["path"][-1]] = v["value"]

    def check():
        return domain(d) if v["op"] == "domain" else snapshot(domain(d), rows)

    if v["valid"]:
        assert check() == target
    else:
        with pytest.raises(Invalid):
            check()


def test_typed():
    d = domain(load("ledger"))
    rows = load("ledger-items")
    entry = rows[2]
    token = '["entry",0,["statement","2026-11"],["account","acct-7"]]'
    assert identity(entry["key"]) == token
    assert identity(entry["key"] | {"pk": -0.0}) == token
    assert identity(entry["key"] | {"pk": "0"}) != token
    assert parent(entry["key"]) == rows[1]["key"]
    assert parent(rows[0]["key"]) is None
    assert identity({"kt": "team", "pk": "🏟"}) == '["team","🏟"]'
    for v in ["\x00", "\ud800", True, None, float("inf"), {}]:
        with pytest.raises(Invalid):
            identity({"kt": "team", "pk": v})
    with pytest.raises(Invalid):
        key(d, {"kt": "toString", "pk": "a"})


def test_partial():
    d = domain(load("ledger"))
    row = load("ledger-items")[2]
    view = project(d, row, "summary")
    assert view["fields"] == {"amountMinor": -1250, "currency": "USD"}
    with pytest.raises(Invalid):
        item(d, view)
    with pytest.raises(Invalid):
        project(d, row, "internal")
    new = patch(d, row, {"amountMinor": 0}, ["amountMinor"])
    assert new["category"] == "books" and new["amountMinor"] == 0
    new["key"]["loc"][0]["lk"] = "new"
    assert row == load("ledger-items")[2]
    for diff in [{"amountMinor": "0"}, {"category": "music"}, {"key": row["key"]}, {}]:
        with pytest.raises(Invalid):
            patch(d, row, diff, ["amountMinor", "key"])


def test_tombstones():
    d = load("ledger")
    d["items"]["account"]["fields"]["label"] = {"type": "boolean", "nullable": True}
    first = load("ledger-items")[0]
    first["events"]["deleted"] = {"at": "2024-02-29T23:59:59.123Z"}
    for label in [None, True, False]:
        item(domain(d), first | {"label": label})
    with pytest.raises(Invalid):
        item(d, first)


@pytest.mark.parametrize("time", ["24:00:00", "23:60:00", "23:59:60", "29:30:00"])
def test_utc_clock_never_normalizes_out_of_profile_times(time):
    d = domain(load("ledger"))
    row = load("ledger-items")[2]
    row["events"]["updated"]["at"] = f"2026-11-02T{time}.000Z"
    with pytest.raises(Invalid):
        item(d, row)


def test_integral_numbers_are_returned_in_integer_form():
    spec = load("ledger")
    spec["version"] = 1.0
    d = domain(spec)
    row = load("ledger-items")[2]
    row["key"]["pk"] = -0.0
    row["amountMinor"] = -1250.0
    assert type(d["version"]) is int
    assert type(key(d, row["key"])["pk"]) is int
    assert type(item(d, row)["amountMinor"]) is int
    assert (
        type(parent({"kt": "child", "pk": "u", "loc": [{"kt": "root", "lk": -0.0}]})["pk"])
        is int
    )
    assert type(row["key"]["pk"]) is float


@pytest.mark.parametrize("names", [None, "categoryX", ["category", None]])
def test_require_writable_names(names):
    with pytest.raises(Invalid, match="PATCH"):
        patch(domain(load("ledger")), load("ledger-items")[2], {"category": "travel"}, names)
