
import pytest

from agenttest.testing.fixtures import (
    Fixture,
    FixtureCache,
    FixtureManager,
    FixtureSession,
)


def test_fixture_resolves_value():
    manager = FixtureManager({
        "username": Fixture(provider=lambda: "alice")
    })

    assert manager.resolve("username") == "alice"


def test_fixture_resolves_dependencies():
    manager = FixtureManager({
        "database": Fixture(
            provider=lambda: "test_db",
        ),
        "user": Fixture(
            provider=lambda database: f"user_in_{database}",
            dependencies=("database",),
        ),
    })

    assert manager.resolve("user") == "user_in_test_db"


def test_function_scope_creates_new_value():
    calls = []

    manager = FixtureManager({
        "resource": Fixture(
            provider=lambda: calls.append("created") or object(),
            scope="function",
        )
    })

    first_cache = manager.resolve_all()
    second_cache = manager.resolve_all()

    assert first_cache["resource"] is not second_cache["resource"]
    assert len(calls) == 2


def test_suite_scope_reuses_value():
    calls = []

    manager = FixtureManager({
        "resource": Fixture(
            provider=lambda: calls.append("created") or object(),
            scope="suite",
        )
    })

    first = manager.resolve("resource")
    second = manager.resolve("resource")

    assert first is second
    assert len(calls) == 1


def test_session_scope_reuses_value_across_managers():
    calls = []
    session = FixtureSession()

    fixtures = {
        "resource": Fixture(
            provider=lambda: calls.append("created") or object(),
            scope="session",
        )
    }

    manager_one = FixtureManager(fixtures, session=session)
    manager_two = FixtureManager(fixtures, session=session)

    first = manager_one.resolve("resource")
    second = manager_two.resolve("resource")

    assert first is second
    assert len(calls) == 1


def test_fixture_teardown_runs_in_reverse_order():
    events = []

    manager = FixtureManager({
        "database": Fixture(
            provider=lambda: "db",
            teardown=lambda value: events.append("database_closed"),
        ),
        "user": Fixture(
            provider=lambda database: "alice",
            dependencies=("database",),
            teardown=lambda value: events.append("user_deleted"),
        ),
    })

    function_cache = FixtureCache()

    manager.resolve("user", function_cache)
    manager.close_function(function_cache)

    assert events == ["user_deleted", "database_closed"]


def test_fixture_rejects_unknown_dependency():
    with pytest.raises(ValueError, match="unknown fixture"):
        FixtureManager({
            "user": Fixture(
                provider=lambda database: "alice",
                dependencies=("database",),
            )
        })


def test_fixture_rejects_circular_dependency():
    with pytest.raises(ValueError, match="Circular"):
        FixtureManager({
            "a": Fixture(
                provider=lambda b: b,
                dependencies=("b",),
            ),
            "b": Fixture(
                provider=lambda a: a,
                dependencies=("a",),
            ),
        })


def test_long_lived_fixture_cannot_depend_on_short_lived_fixture():
    with pytest.raises(ValueError, match="shorter-lived"):
        FixtureManager({
            "temporary": Fixture(
                provider=lambda: "temporary",
                scope="function",
            ),
            "shared": Fixture(
                provider=lambda temporary: temporary,
                dependencies=("temporary",),
                scope="suite",
            ),
        })


@pytest.mark.asyncio
async def test_async_fixture_resolution():
    async def create_database():
        return "async_db"

    manager = FixtureManager({
        "database": Fixture(provider=create_database)
    })

    assert await manager.resolve_async("database") == "async_db"


@pytest.mark.asyncio
async def test_async_fixture_teardown():
    events = []

    async def teardown(value):
        events.append(f"closed_{value}")

    manager = FixtureManager({
        "database": Fixture(
            provider=lambda: "db",
            teardown=teardown,
        )
    })

    function_cache = FixtureCache()

    manager.resolve("database", function_cache)
    await manager.aclose_function(function_cache)

    assert events == ["closed_db"]


@pytest.mark.asyncio
async def test_async_fixture_dependencies():
    async def create_database():
        return "db"

    async def create_user(database):
        return f"user_in_{database}"

    manager = FixtureManager({
        "database": Fixture(provider=create_database),
        "user": Fixture(
            provider=create_user,
            dependencies=("database",),
        ),
    })

    assert await manager.resolve_async("user") == "user_in_db"


def test_session_cleanup():
    events = []
    session = FixtureSession()

    manager = FixtureManager({
        "resource": Fixture(
            provider=lambda: "shared",
            scope="session",
            teardown=lambda value: events.append(value),
        )
    }, session=session)

    manager.resolve("resource")
    session.close()

    assert events == ["shared"]
