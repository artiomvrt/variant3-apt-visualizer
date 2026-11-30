"""Чтение простого тестового графа зависимостей."""

from collections import deque
import re
from pathlib import Path
from typing import Callable


def load_test_graph(file_path: str) -> dict[str, list[str]]:
    """Читает связи вида A -> B из тестового файла."""
    graph: dict[str, list[str]] = {}
    for line_number, line in enumerate(
        Path(file_path).read_text(encoding="utf-8").splitlines(), start=1
    ):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "->" not in line:
            raise ValueError(f"Строка {line_number}: ожидается связь A -> B.")
        package, dependency = (part.strip() for part in line.split("->", 1))
        if not re.fullmatch(r"[A-Z]+", package) or not re.fullmatch(
            r"[A-Z]+", dependency
        ):
            message = f"Строка {line_number}: используйте большие буквы."
            raise ValueError(message)
        graph.setdefault(package, []).append(dependency)
        graph.setdefault(dependency, [])
    return graph


def build_bfs(
    start: str, get_dependencies: Callable[[str], list[str]]
) -> dict[str, list[str]]:
    """Строит граф BFS, рекурсивно обрабатывая очередь пакетов."""
    graph: dict[str, list[str]] = {}
    visited = set()
    queue = deque([start])

    def visit_queue() -> None:
        """Обрабатывает следующий пакет в очереди."""
        if not queue:
            return
        package = queue.popleft()
        if package in visited:
            visit_queue()
            return
        visited.add(package)
        dependencies = get_dependencies(package)
        graph[package] = dependencies
        for dependency in dependencies:
            if dependency not in visited:
                queue.append(dependency)
        visit_queue()

    visit_queue()
    return graph


def installation_order(graph: dict[str, list[str]], start: str) -> list[str]:
    """Возвращает зависимости перед пакетом, который от них зависит."""
    visited = set()
    result = []

    def visit(package: str) -> None:
        """Добавляет пакет после обхода его зависимостей."""
        if package in visited:
            return
        visited.add(package)
        for dependency in graph.get(package, []):
            visit(dependency)
        result.append(package)

    visit(start)
    return result

