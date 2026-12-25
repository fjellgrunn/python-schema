# Verify fjell-schema 0.1.0

## Reproduce from source

[Baseline 0.1.0 at 753e07854c97](https://github.com/fjellgrunn/python-schema/tree/753e07854c97d16976d61db24fa3259d154c6f74) · [Evidence file](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/tests/test_profile.py)

Run source checks only from a clean, trusted checkout. An installed package may omit the test suite. Read the test file, fixtures, hooks and service requirements before running any commands. Installation may download dependencies and execute project build steps.

Start in a fresh Python 3.11+ virtual environment with Git available. Read skipped-test reasons. A skipped service case gives no backend result.

```sh
python -m pip install -e '.[dev]'
python -m pip check
python -m pytest -q tests/test_profile.py
```

## Test the consumer separately

The following is a proposed application exercise. The linked source check covers one part of the problem. It cannot certify the consuming application.

1. Describe a numeric entry ID, its account owner, an amount and a private note. Read a complete Item, project the allowed fields and edit only the amount.
2. **Observe success.** The public view contains the permitted fields. Applying the permitted edit to the original retains its private note and identity.
3. **Break one assumption.** Submit a patch that supplies an owner or a private field outside the view. The request must fail before any write.
4. **Check the boundary.** A view deliberately omits information. Replacing the full record with a view destroys data even when all visible fields look right.

Start with an assertion that fails for the intended reason. A missing tool, permission failure or skipped case cannot serve as that failure. Restore the correct implementation, repeat both checks and keep the failing fixture in the suite.

## Handoff

Return the domain version, permitted field names and comparisons of the full record before and after the edit.

Record the revision, runtime, command, exit status and skipped services. Separate the observed baseline, the observed application result and what remains unverified. Stop when the version or surface differs from the one reviewed. Request an updated source reference before proceeding.

[Integration](use.md) · [Machine contract](../FJELL_AGENT.json)
