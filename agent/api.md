# Source map · fjell-schema 0.1.0

Inspect `fjell_schema`. Confirm the distribution and the loaded module belong to the same virtual environment.

## Start here

- [`domain`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/src/fjell_schema/__init__.py#L83) · declaration
- [`key`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/src/fjell_schema/__init__.py#L175) · declaration
- [`item`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/src/fjell_schema/__init__.py#L204) · declaration
- [`snapshot`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/src/fjell_schema/__init__.py#L236) · declaration
- [`project`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/src/fjell_schema/__init__.py#L250) · declaration
- [`patch`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/src/fjell_schema/__init__.py#L262) · declaration

Load a domain as data and validate the original dictionary before projecting it. Include the distinction between a missing field, None and zero in the edit test.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`test_case`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/tests/test_profile.py#L14)
- [`test_typed`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/tests/test_profile.py#L34)
- [`test_partial`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/tests/test_profile.py#L52)
- [`test_tombstones`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/tests/test_profile.py#L70)
- [`test_utc_clock_never_normalizes_out_of_profile_times`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/tests/test_profile.py#L82)
- [`test_integral_numbers_are_returned_in_integer_form`](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/tests/test_profile.py#L90)

The [reference file](https://github.com/fjellgrunn/python-schema/blob/753e07854c97d16976d61db24fa3259d154c6f74/tests/test_profile.py) comes from `753e07854c97d16976d61db24fa3259d154c6f74`. Its SHA-256 is `451c7ed1ebae1d835f34317b03f51bfc89850ed3cb3bbdd3d275dcd8aca93d6c`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Submit a patch that supplies an owner or a private field outside the view. The request must fail before any write.

[Run the source checks](verify.md) · [Plan an integration](use.md)
