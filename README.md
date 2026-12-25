[![Fjell Schema · Python. Describe a portable Item.](https://raw.githubusercontent.com/fjellgrunn/.github/852d51c72c2be6148576036a765d66b113c54f45/art/python-schema.jpg)](https://getfjell.com/schema.html?language=python)

[Field guide](https://getfjell.com/schema.html?language=python) · [Diagram](https://getfjell.com/diagrams.html?language=python#flow-schema) · [Connections](https://getfjell.com/architecture.html?language=python#part-schema) · [Playbook](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/docs/playbooks.md) · [For agents](https://getfjell.com/agents.html)

# Fjell Schema · Python

> Describe what a complete record must contain. Try a missing required field and a reference to an independent record.

Define an Item once. Validate its exact wire shape, local identifier type,
owner chain, independent references and permitted views. The same domain and
acceptance cases run natively in TypeScript, Python and Rust.

**Source release 0.1.0** · [Specification](https://github.com/fjellgrunn/specification) · [Conformance](https://github.com/fjellgrunn/conformance) · [Playbook](docs/playbooks.md) · [Agent guide](AGENTS.md) · [TypeScript](https://github.com/fjellgrunn/schema) · [Rust](https://github.com/fjellgrunn/rust-schema)

## Run locally

Python 3.11+ and pip in a fresh virtual environment.  Run at the repository root.

```sh
python -m pip install -e ".[dev]"
ruff check src tests && ruff format --check src tests
mypy src && python -m pytest && python examples/demo.py && python -m build
```

```python
from fjell_schema import domain, snapshot, project, patch

d = domain(profile)
entry = snapshot(d, records)[2]
card = project(d, entry, "summary")
changed = patch(d, entry, {"category": "rail"}, ["category"])
```

See [the complete example](examples/demo.py).

## Which check belongs where?

| Boundary | Function | Guarantee |
| --- | --- | --- |
| Loading configuration | `domain` | Names, integer bounds, ancestor order, references and view declarations agree |
| Reading a single authorized record | `item` | Complete event and data fields, exact key and reference shapes |
| Importing a complete snapshot | `snapshot` | Every parent and referenced key exists, with no duplicate identities |
| Display | `project` | Only the selected scalar fields and typed identity are returned |
| Editing | `patch` | Revalidates an explicit field allow-list against a full record |

`identity` encodes a key as compact JSON. `parent` drops the local key and
promotes the first location. Call `key` with a validated domain to enforce the
route's declared ID type. Pass the same unchanged validated domain to each
operation. Always parse bounded JSON and reject duplicate object members before
validation. A partial page cannot prove snapshot closure.

Authorization, lifecycle policies, uniqueness of a business attribute, view
freshness and write concurrency remain application decisions. A valid reference
identifies a target. Access must be checked separately on every traversal.
This opt-in subset of Fjell 5 uses required scalar fields and key-only
references. It deliberately rejects populated relationships and unknown fields.
See [Cup](fixtures/cup.json), [Ledger](fixtures/ledger.json) and the
[shared positive and negative cases](fixtures/cases.json).



The synthetic Cup and Ledger records are adapted from [example-team](https://github.com/fjellgrunn/example-team/tree/785acd728d555d5a5e91841f5bb22b3ba64e72cc/fixtures) under Apache-2.0.
