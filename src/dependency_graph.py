"""Чтение простого тестового графа зависимостей."""

import re
from pathlib import Path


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

