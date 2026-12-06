from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Uygulamaya gerçek sunucu açmadan istek atan test istemcisi."""
    with TestClient(app) as c:
        yield c
