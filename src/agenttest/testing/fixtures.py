import inspect
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Literal

from exceptiongroup import ExceptionGroup

FixtureScope = Literal["function", "suite", "session"]


@dataclass(frozen=True)
class Fixture:
    """Defines a resource that can be injected into test cases."""

    provider: Callable[..., Any]
    dependencies: tuple[str, ...] = ()
    scope: FixtureScope = "function"
    teardown: Callable[[Any], Any] | None = None

    def __post_init__(self) -> None:
        if not callable(self.provider):
            raise TypeError("Fixture provider must be callable.")

        if self.scope not in {"function", "suite", "session"}:
            raise ValueError(
                "Fixture scope must be 'function', 'suite', or 'session'."
            )

        if self.teardown is not None and not callable(self.teardown):
            raise TypeError("Fixture teardown must be callable.")

        if not isinstance(self.dependencies, tuple):
            raise TypeError("Fixture dependencies must be a tuple.")

        if not all(
            isinstance(name, str) and name.strip()
            for name in self.dependencies
        ):
            raise ValueError(
                "Fixture dependency names must be non-empty strings."
            )

        if len(self.dependencies) != len(set(self.dependencies)):
            raise ValueError("Fixture dependencies must be unique.")


@dataclass
class FixtureCache:
    """Stores fixture values and their cleanup callbacks."""

    values: dict[str, Any] = field(default_factory=dict)
    cleanup: list[tuple[Callable[[Any], Any], Any]] = field(
        default_factory=list
    )


class FixtureSession:
    """Shares session-scoped fixtures across multiple suites."""

    def __init__(self) -> None:
        self.cache = FixtureCache()

    def close(self) -> None:
        """Clean up session fixtures synchronously."""

        FixtureManager._close_cache_sync(self.cache)

    async def aclose(self) -> None:
        """Clean up session fixtures asynchronously."""

        await FixtureManager._close_cache_async(self.cache)


class FixtureManager:
    """Resolves fixture dependencies and manages fixture lifecycles."""

    def __init__(
        self,
        fixtures: dict[str, Fixture],
        session: FixtureSession | None = None,
    ) -> None:
        if not isinstance(fixtures, dict):
            raise TypeError("fixtures must be a dictionary.")

        for name, fixture in fixtures.items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Fixture names must be non-empty strings.")

            if not isinstance(fixture, Fixture):
                raise TypeError(
                    f"Fixture '{name}' must be a Fixture instance."
                )

        self.fixtures = dict(fixtures)
        self.session = session if session is not None else FixtureSession()
        self.suite_cache = FixtureCache()

        self._validate_dependencies()

    def _validate_dependencies(self) -> None:
        """Validate fixture dependencies, scopes, and circular references."""

        scope_order = {
            "session": 0,
            "suite": 1,
            "function": 2,
        }

        for name, fixture in self.fixtures.items():
            for dependency in fixture.dependencies:
                if dependency not in self.fixtures:
                    raise ValueError(
                        f"Fixture '{name}' depends on unknown fixture "
                        f"'{dependency}'."
                    )

                dependency_fixture = self.fixtures[dependency]

                if (
                    scope_order[dependency_fixture.scope]
                    > scope_order[fixture.scope]
                ):
                    raise ValueError(
                        f"Fixture '{name}' with scope '{fixture.scope}' "
                        f"cannot depend on shorter-lived fixture "
                        f"'{dependency}' with scope "
                        f"'{dependency_fixture.scope}'."
                    )

        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(name: str) -> None:
            if name in visiting:
                raise ValueError(
                    "Circular fixture dependency detected."
                )

            if name in visited:
                return

            visiting.add(name)

            for dependency in self.fixtures[name].dependencies:
                visit(dependency)

            visiting.remove(name)
            visited.add(name)

        for name in self.fixtures:
            visit(name)

    def _get_cache(
        self,
        fixture: Fixture,
        function_cache: FixtureCache,
    ) -> FixtureCache:
        if fixture.scope == "function":
            return function_cache

        if fixture.scope == "suite":
            return self.suite_cache

        return self.session.cache

    def _resolve(
        self,
        name: str,
        function_cache: FixtureCache,
        resolving: set[str],
    ) -> Any:
        if name not in self.fixtures:
            raise ValueError(f"Unknown fixture '{name}'.")

        if name in resolving:
            raise ValueError("Circular fixture dependency detected.")

        fixture = self.fixtures[name]
        cache = self._get_cache(fixture, function_cache)

        if name in cache.values:
            return cache.values[name]

        resolving.add(name)

        try:
            dependencies = {
                dependency: self._resolve(
                    dependency,
                    function_cache,
                    resolving,
                )
                for dependency in fixture.dependencies
            }

            value = fixture.provider(**dependencies)

            if inspect.isawaitable(value):
                if inspect.iscoroutine(value):
                    value.close()

                raise TypeError(
                    f"Fixture '{name}' is asynchronous. "
                    "Use resolve_async()."
                )

            cache.values[name] = value

            if fixture.teardown is not None:
                cache.cleanup.append((fixture.teardown, value))

            return value

        finally:
            resolving.remove(name)

    def resolve(
        self,
        name: str,
        function_cache: FixtureCache | None = None,
    ) -> Any:
        """Resolve one fixture and its dependencies."""

        cache = (
            function_cache
            if function_cache is not None
            else FixtureCache()
        )

        return self._resolve(name, cache, set())

    def resolve_all(
        self,
        function_cache: FixtureCache | None = None,
    ) -> dict[str, Any]:
        """Resolve all registered fixtures."""

        cache = (
            function_cache
            if function_cache is not None
            else FixtureCache()
        )

        return {
            name: self.resolve(name, cache)
            for name in self.fixtures
        }

    async def _resolve_async(
        self,
        name: str,
        function_cache: FixtureCache,
        resolving: set[str],
    ) -> Any:
        if name not in self.fixtures:
            raise ValueError(f"Unknown fixture '{name}'.")

        if name in resolving:
            raise ValueError("Circular fixture dependency detected.")

        fixture = self.fixtures[name]
        cache = self._get_cache(fixture, function_cache)

        if name in cache.values:
            return cache.values[name]

        resolving.add(name)

        try:
            dependencies = {
                dependency: await self._resolve_async(
                    dependency,
                    function_cache,
                    resolving,
                )
                for dependency in fixture.dependencies
            }

            value = fixture.provider(**dependencies)

            if inspect.isawaitable(value):
                value = await value

            cache.values[name] = value

            if fixture.teardown is not None:
                cache.cleanup.append((fixture.teardown, value))

            return value

        finally:
            resolving.remove(name)

    async def resolve_async(
        self,
        name: str,
        function_cache: FixtureCache | None = None,
    ) -> Any:
        """Asynchronously resolve one fixture and its dependencies."""

        cache = (
            function_cache
            if function_cache is not None
            else FixtureCache()
        )

        return await self._resolve_async(name, cache, set())

    async def resolve_all_async(
        self,
        function_cache: FixtureCache | None = None,
    ) -> dict[str, Any]:
        """Asynchronously resolve all registered fixtures."""

        cache = (
            function_cache
            if function_cache is not None
            else FixtureCache()
        )

        return {
            name: await self.resolve_async(name, cache)
            for name in self.fixtures
        }

    @staticmethod
    def _close_cache_sync(cache: FixtureCache) -> None:
        """Execute cleanup callbacks in reverse creation order."""

        errors: list[Exception] = []

        while cache.cleanup:
            teardown, value = cache.cleanup.pop()

            try:
                result = teardown(value)

                if inspect.isawaitable(result):
                    if inspect.iscoroutine(result):
                        result.close()

                    raise TypeError(
                        "Async fixture teardown requires aclose()."
                    )

            except Exception as error:  # noqa: BLE001
                errors.append(error)

        cache.values.clear()

        if errors:
            raise ExceptionGroup(
                "One or more fixture teardowns failed.",
                errors,
            )

    @staticmethod
    async def _close_cache_async(cache: FixtureCache) -> None:
        """Execute synchronous and asynchronous cleanup callbacks."""

        errors: list[Exception] = []

        while cache.cleanup:
            teardown, value = cache.cleanup.pop()

            try:
                result = teardown(value)

                if inspect.isawaitable(result):
                    await result

            except Exception as error:  # noqa: BLE001
                errors.append(error)

        cache.values.clear()

        if errors:
            raise ExceptionGroup(
                "One or more fixture teardowns failed.",
                errors,
            )

    def close_function(self, cache: FixtureCache) -> None:
        """Clean up function-scoped fixtures."""

        self._close_cache_sync(cache)

    async def aclose_function(self, cache: FixtureCache) -> None:
        """Asynchronously clean up function-scoped fixtures."""

        await self._close_cache_async(cache)

    def close_suite(self) -> None:
        """Clean up suite-scoped fixtures."""

        self._close_cache_sync(self.suite_cache)

    async def aclose_suite(self) -> None:
        """Asynchronously clean up suite-scoped fixtures."""

        await self._close_cache_async(self.suite_cache)
