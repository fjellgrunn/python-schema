import json
from pathlib import Path

from fjell_schema import domain, project, snapshot


def load(name):
    return json.loads((Path(__file__).parents[1] / "fixtures" / (name + ".json")).read_text())


profile = domain(load("ledger"))
rows = snapshot(profile, load("ledger-items"))
print(json.dumps(project(profile, rows[2], "summary"), indent=2))
