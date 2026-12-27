import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from challenge import create_app  # noqa: E402
from challenge.config import Settings  # noqa: E402

FLAG = "CF26{only_for_tests}"


@pytest.fixture
def make_client():
    def make(**options):
        return create_app(Settings(**{"flag": FLAG, **options})).test_client()
    return make


@pytest.fixture
def client(make_client):
    return make_client()
