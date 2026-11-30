"""Формирование DOT-файла и PNG через Graphviz."""

import shutil
import subprocess
from pathlib import Path


def escape_name(name: str) -> str:
    """Экранирует имя узла для строкового значения в DOT."""
    return name.replace("\\", "\\\\").replace('"', '\\"')


def graph_to_dot(graph: dict[str, list[str]]) -> str:
    """Преобразует список связей в текст диаграммы Graphviz."""
    lines = ["digraph dependencies {", "  rankdir=LR;"]
    for package in sorted(graph):
        dependencies = graph[package]
        if not dependencies:
            lines.append(f'  "{escape_name(package)}";')
        for dependency in sorted(dependencies):
            source = escape_name(package)
            target = escape_name(dependency)
            lines.append(f'  "{source}" -> "{target}";')
    lines.append("}")
    return "\n".join(lines) + "\n"


def render_graph(graph: dict[str, list[str]], image_file: Path) -> Path:
    """Сохраняет DOT и просит Graphviz создать PNG."""
    image_file.parent.mkdir(parents=True, exist_ok=True)
    dot_file = image_file.with_suffix(".dot")
    dot_file.write_text(graph_to_dot(graph), encoding="utf-8")

    graphviz = shutil.which("dot")
    if graphviz is None:
        raise ValueError("Не найден Graphviz: установите команду dot.")

    result = subprocess.run(
        [graphviz, "-Tpng", str(dot_file), "-o", str(image_file)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        message = result.stderr.strip() or "Graphviz не смог создать PNG."
        raise ValueError(message)
    return dot_file

