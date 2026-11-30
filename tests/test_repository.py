"""Проверки разбора индекса пакетов Ubuntu."""

import unittest

from src.repository import dependency_names, direct_dependencies, parse_packages
from src.dependency_graph import build_bfs, installation_order


class RepositoryTests(unittest.TestCase):
    """Проверяет выбор пакета и чтение его прямых зависимостей."""

    def test_parses_package_and_wrapped_dependencies(self) -> None:
        """Объединяет продолжение поля и разбирает версии зависимостей."""
        text = (
            "Package: demo\n"
            "Version: 1.2\n"
            "Pre-Depends: base (>= 1),\n"
            " helper\n"
            "Depends: liba | libb, libc\n\n"
            "Package: base\n"
            "Version: 1\n"
        )
        records = parse_packages(text)

        self.assertEqual(
            direct_dependencies(records, "demo", "1.2"),
            ["base", "helper", "liba", "libc"],
        )

    def test_splits_dependency_constraints(self) -> None:
        """Не принимает запятую внутри ограничения версии за разделитель."""
        self.assertEqual(
            dependency_names("liba (>= 1, < 2), libb"), ["liba", "libb"]
        )

    def test_bfs_stops_on_a_cycle(self) -> None:
        """Обходит каждый узел циклического графа один раз."""
        graph = {"A": ["B"], "B": ["C"], "C": ["A"]}
        result = build_bfs("A", lambda package: graph.get(package, []))

        self.assertEqual(set(result), {"A", "B", "C"})

    def test_install_order_places_dependencies_first(self) -> None:
        """Ставит дочерние пакеты раньше корневого пакета."""
        graph = {"A": ["B"], "B": ["C"], "C": []}

        self.assertEqual(installation_order(graph, "A"), ["C", "B", "A"])

