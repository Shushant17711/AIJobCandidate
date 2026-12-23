"""The API tests edit data/*.json through real endpoints. Put the files back afterwards, so a
test run never changes how the application scores people."""

from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parent.parent / "data"


@pytest.fixture(autouse=True)
def restore_data_files():
    before = {p: p.read_bytes() for p in DATA.glob("*.json")}
    yield
    for path, content in before.items():
        if not path.exists() or path.read_bytes() != content:
            path.write_bytes(content)
