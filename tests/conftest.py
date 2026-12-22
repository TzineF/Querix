import pytest

from unittest.mock import MagicMock, AsyncMock

from backend.app import app
from backend.connections.service import get_database_target
from backend.database.session import get_db


@pytest.fixture(autouse=True)
def mock_api_database(request):

    if request.module.__name__.split(".")[-1] != "test_api":
        yield
        return

    db = MagicMock()

    db.commit = AsyncMock()
    db.rollback = AsyncMock()
    db.flush = AsyncMock()
    db.refresh = AsyncMock()
    db.execute = AsyncMock()
    db.close = AsyncMock()

    async def override_get_db():
        yield db

    previous = app.dependency_overrides.get(get_db)

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_database_target] = lambda: None

    try:
        yield db

    finally:

        app.dependency_overrides.pop(get_database_target, None)

        if previous is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous



@pytest.fixture(autouse=True)
def mock_api_rate_limit(request, monkeypatch):

    if request.module.__name__.split(".")[-1] == "test_api":

        monkeypatch.setattr(
            "backend.security.rate_limit.check_rate_limit",
            lambda user_id: (True, 60)
        )
