# Rend les scripts du projet importables depuis les tests.
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from valider_et_calculer import compute_kpis, load_tables  # noqa: E402


@pytest.fixture(scope="session")
def tables():
    return load_tables()


@pytest.fixture(scope="session")
def kpis(tables):
    return compute_kpis(tables)
