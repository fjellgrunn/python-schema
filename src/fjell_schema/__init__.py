"""Portable Fjell profile 1. Supply bounded parsed JSON, never untrusted objects."""

import json
import re
from collections.abc import Sequence
from datetime import datetime
from typing import Any, TypeAlias, cast

Record: TypeAlias = dict[str, Any]
_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,63}", re.ASCII)
_RESERVED = {
    "constructor",
    "prototype",
    "toString",
    "toLocaleString",
    "hasOwnProperty",
    "valueOf",
    "isPrototypeOf",
    "propertyIsEnumerable",
}
_MAX = 9007199254740991
_STAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]\.[0-9]{3}Z"
)


class Invalid(ValueError):
    """Stable category, structural location. Does not print record contents."""

    def __init__(self, code: str, path: str):
        super().__init__(f"{code} at {path}")
        self.code, self.path = code, path


def _require(ok: object, code: str, path: str) -> None:
    if not ok:
        raise Invalid(code, path)


def _obj(x: Any, fields: set[str]) -> bool:
    return isinstance(x, dict) and x.keys() == fields


def _name(x: Any) -> bool:
    return isinstance(x, str) and _NAME.fullmatch(x) is not None and x not in _RESERVED


def _names(xs: Any) -> bool:
    return isinstance(xs, list) and all(map(_name, xs)) and len(xs) == len(set(xs))


def _int(x: Any) -> bool:
    return (type(x) is int or (type(x) is float and x.is_integer())) and abs(x) <= _MAX


def _canonical(value: Any) -> Any:
    """Copy validated JSON, representing every portable integer with int."""
    if isinstance(value, dict):
        return {k: _canonical(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_canonical(v) for v in value]
    return int(value) if type(value) is float else value


def _text(x: Any) -> bool:
    return isinstance(x, str) and not re.search(r"[\x00\ud800-\udfff]", x)


def _id(x: Any) -> bool:
    return _int(x) or (_text(x) and 0 < len(x) <= 256)


def _stamp(x: Any) -> bool:
    if not isinstance(x, str) or not _STAMP.fullmatch(x):
        return False
    try:
        datetime.fromisoformat(x)
        return True
    except ValueError:
        return False


def domain(raw: Any) -> Record:
    """Check all types before resolving owner chains and reference destinations."""
    _require(
        _obj(raw, {"format", "name", "version", "items"})
        and raw["format"] == "fjell.domain/1"
        and _name(raw["name"])
        and _int(raw["version"])
        and raw["version"] > 0
        and isinstance(raw["items"], dict)
        and raw["items"],
        "DOMAIN",
        "root",
    )
    items = raw["items"]
    for k, v in items.items():
        _require(
            _name(k)
            and _obj(v, {"id", "parents", "fields", "refs", "views"})
            and v["id"] in ("string", "integer")
            and _names(v["parents"])
            and len(v["parents"]) <= 5
            and k not in v["parents"]
            and all(isinstance(v[p], dict) for p in ["fields", "refs", "views"]),
            "DOMAIN",
            "items",
        )
        for label, field in v["fields"].items():
            _require(
                _name(label)
                and label not in ("key", "events", "aggs", "refs")
                and isinstance(field, dict)
                and field.keys() <= {"type", "min", "max", "nullable"}
                and field.get("type") in ("integer", "boolean", "string")
                and isinstance(field.get("nullable", False), bool),
                "DOMAIN",
                k + ".fields",
            )
            for bound in ("min", "max"):
                if bound in field:
                    _require(
                        field["type"] == "integer" and _int(field[bound]),
                        "DOMAIN",
                        k + ".fields",
                    )
            _require(field.get("min", -_MAX) <= field.get("max", _MAX), "DOMAIN", k + ".fields")
        for label, dest in v["refs"].items():
            _require(_name(label) and _name(dest) and dest in items, "DOMAIN", k + ".refs")
        for label, fields in v["views"].items():
            _require(
                _name(label) and _names(fields) and all(x in v["fields"] for x in fields),
                "DOMAIN",
                k + ".views",
            )
    for k, v in items.items():
        for i, p in enumerate(v["parents"]):
            _require(
                p in items and items[p]["parents"] == v["parents"][i + 1 :],
                "DOMAIN",
                k + ".parents",
            )
    return cast(Record, _canonical(raw))


def identity(v: Any) -> str:
    """Encode a validated structural identity, preserving the type of zero."""
    _require(
        (_obj(v, {"kt", "pk"}) or _obj(v, {"kt", "pk", "loc"}))
        and _name(v["kt"])
        and _id(v["pk"]),
        "KEY",
        "key",
    )
    loc = v.get("loc", [])
    _require(isinstance(loc, list) and len(loc) <= 5 and ("loc" not in v or loc), "KEY", "loc")
    parts: list[Any] = [v["kt"], int(v["pk"]) if _int(v["pk"]) else v["pk"]]
    for x in loc:
        _require(_obj(x, {"kt", "lk"}) and _name(x["kt"]) and _id(x["lk"]), "KEY", "loc")
        parts.append([x["kt"], int(x["lk"]) if _int(x["lk"]) else x["lk"]])
    return json.dumps(parts, separators=(",", ":"), ensure_ascii=False)


def parent(k: Record) -> Record | None:
    identity(k)
    if "loc" not in k:
        return None
    first, *rest = k["loc"]
    result = {"kt": first["kt"], "pk": first["lk"]}
    if rest:
        result["loc"] = rest
    return cast(Record, _canonical(result))


def key(d: Record, v: Any) -> Record:
    identity(v)
    kt = v["kt"]
    _require(kt in d["items"], "KEY", "kt")
    spec = d["items"][kt]
    loc = v.get("loc", [])
    _require(
        (spec["id"] == "integer") == _int(v["pk"]) and len(loc) == len(spec["parents"]),
        "KEY",
        kt,
    )
    for i, x in enumerate(loc):
        _require(
            spec["parents"][i] == x["kt"]
            and (d["items"][x["kt"]]["id"] == "integer") == _int(x["lk"]),
            "KEY",
            kt + ".loc",
        )
    return cast(Record, _canonical(v))


def _field(f: Record, v: Any) -> bool:
    if v is None:
        return f.get("nullable") is True
    if f["type"] == "integer":
        return _int(v) and bool(f.get("min", -_MAX) <= v <= f.get("max", _MAX))
    return _text(v) if f["type"] == "string" else isinstance(v, bool)


def item(d: Record, raw: Any) -> Record:
    _require(isinstance(raw, dict), "ITEM", "item")
    kt = key(d, raw.get("key"))["kt"]
    spec = d["items"][kt]
    refs = spec["refs"]
    _require(
        _obj(raw, {"key", "events", *spec["fields"]} | ({"refs"} if refs else set())),
        "ITEM",
        kt,
    )
    events = raw["events"]
    _require(_obj(events, {"created", "updated", "deleted"}), "ITEM", "events")
    for tag, ev in events.items():
        _require(
            _obj(ev, {"at"}) and ((tag == "deleted" and ev["at"] is None) or _stamp(ev["at"])),
            "ITEM",
            "events." + tag,
        )
    for label, field in spec["fields"].items():
        _require(_field(field, raw[label]), "ITEM", kt + "." + label)
    if refs:
        _require(_obj(raw["refs"], set(refs)), "ITEM", "refs")
        for name, target in refs.items():
            ref = raw["refs"][name]
            _require(
                _obj(ref, {"key"}) and key(d, ref["key"])["kt"] == target,
                "ITEM",
                "refs." + name,
            )
    return cast(Record, _canonical(raw))


def snapshot(d: Record, raw: Any) -> list[Record]:
    """Validate a closed snapshot. Do not call this on a paginated subset."""
    _require(isinstance(raw, list), "ITEM", "items")
    rows = [item(d, r) for r in raw]
    tokens = {identity(r["key"]) for r in rows}
    _require(len(tokens) == len(rows), "DUPLICATE", "items")
    for r in rows:
        p = parent(r["key"])
        _require(p is None or identity(p) in tokens, "MISSING", "parent")
        for ref in r.get("refs", {}).values():
            _require(identity(ref["key"]) in tokens, "MISSING", "ref")
    return rows


def project(d: Record, raw: Any, view: str) -> Record:
    row = item(d, raw)
    views = d["items"][row["key"]["kt"]]["views"]
    _require(_name(view) and view in views, "VIEW", "view")
    return {
        "format": "fjell.view/1",
        "key": row["key"],
        "view": view,
        "fields": {f: row[f] for f in views[view]},
    }


def patch(d: Record, raw: Any, changes: Any, writable: Sequence[str]) -> Record:
    """Apply an explicit, caller-authorized field patch and revalidate."""
    row = item(d, raw)
    spec = d["items"][row["key"]["kt"]]
    _require(
        isinstance(changes, dict)
        and changes
        and isinstance(writable, Sequence)
        and not isinstance(writable, (str, bytes))
        and all(_name(k) for k in writable)
        and all(k in spec["fields"] and k in writable for k in changes),
        "PATCH",
        "fields",
    )
    return item(d, row | changes)
