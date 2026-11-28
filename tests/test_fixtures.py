"""Golden files: one example of every model, compared byte for byte.

A wire change cannot slip through. If a golden file has to change, decide
whether PROTOCOL_VERSION changes too, then run:
    VAHAK_UPDATE_GOLDEN=1 uv run pytest
"""

import importlib
import json
import os
import pkgutil
from pathlib import Path

import pytest
from examples import EXAMPLES
from pydantic import BaseModel

import vahak_protocol
from vahak_protocol.common import WireModel

FIXTURES = Path(__file__).parent / "fixtures"


def all_models() -> set[type[BaseModel]]:
    found: set[type[BaseModel]] = set()
    for info in pkgutil.iter_modules(vahak_protocol.__path__):
        module = importlib.import_module(f"vahak_protocol.{info.name}")
        for value in vars(module).values():
            if (
                isinstance(value, type)
                and issubclass(value, WireModel)
                and value is not WireModel
                and value.__module__ == module.__name__
            ):
                found.add(value)
    return found


def test_every_model_has_an_example():
    missing = {m.__name__ for m in all_models()} - {type(e).__name__ for e in EXAMPLES}
    assert not missing


def test_no_stale_fixture_files():
    assert {p.stem for p in FIXTURES.glob("*.json")} == {type(e).__name__ for e in EXAMPLES}


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda e: type(e).__name__)
def test_fixture_round_trip(example):
    path = FIXTURES / f"{type(example).__name__}.json"
    rendered = json.dumps(example.model_dump(mode="json"), indent=2, sort_keys=True) + "\n"
    if os.environ.get("VAHAK_UPDATE_GOLDEN"):
        path.write_text(rendered)
    assert path.read_text() == rendered
    assert type(example).model_validate_json(path.read_text()) == example


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda e: type(e).__name__)
def test_unknown_fields_are_ignored(example):
    data = example.model_dump(mode="json") | {"added_by_a_newer_peer": 1}
    assert type(example).model_validate(data) == example
