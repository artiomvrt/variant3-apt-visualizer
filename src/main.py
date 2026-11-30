"""Точка входа программы визуализации зависимостей."""

import argparse
import sys
from pathlib import Path

from config import Settings, read_settings
from dependency_graph import build_bfs, installation_order, load_test_graph
from repository import (
    dependencies_for_name,
    direct_dependencies,
    parse_packages,
    read_packages_index,
)
from visualizer import render_graph


def print_settings(settings: Settings) -> None:
    """Печатает настройки в формате ключ-значение."""
    print("--- Конфигурация ---")
    print(f"Пакет: {settings.package}")
    print(f"Репозиторий: {settings.repository}")
    print(f"Тестовый режим: {settings.test_mode}")
    print(f"Версия: {settings.version}")
    print(f"Файл изображения: {settings.image_file}")
    print(f"Порядок установки: {settings.show_install_order}")


def main() -> int:
    """Разбирает аргументы и запускает выбранный этап."""
    parser = argparse.ArgumentParser(description="Граф зависимостей Ubuntu")
    parser.add_argument("--config", default="config.ini", help="INI-файл")
    args = parser.parse_args()

    try:
        settings = read_settings(Path(args.config))
    except ValueError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    print_settings(settings)
    try:
        if settings.test_mode:
            source_graph = load_test_graph(settings.repository)
            if settings.package not in source_graph:
                raise ValueError(
                    f"Пакет {settings.package} не найден в тестовом графе."
                )
            dependencies = source_graph[settings.package]
            graph = build_bfs(
                settings.package, lambda name: source_graph.get(name, [])
            )
        else:
            index_text = read_packages_index(settings.repository)
            records = parse_packages(index_text)
            dependencies = direct_dependencies(
                records, settings.package, settings.version
            )
            graph = build_bfs(
                settings.package,
                lambda name: dependencies_for_name(
                    records, name, settings.package, settings.version
                ),
            )
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    print(f"Прямые зависимости пакета {settings.package}:")
    if dependencies:
        for dependency in dependencies:
            print(f"- {dependency}")
    else:
        print("Нет прямых зависимостей.")
    print(f"Всего пакетов в графе: {len(graph)}")
    for package, children in graph.items():
        values = ", ".join(children) if children else "нет зависимостей"
        print(f"{package}: {values}")
    if settings.show_install_order:
        order = installation_order(graph, settings.package)
        print("Порядок установки, сначала зависимости:")
        print(" -> ".join(order))
    try:
        dot_file = render_graph(graph, settings.image_file)
    except (OSError, ValueError) as error:
        print(f"Ошибка визуализации: {error}", file=sys.stderr)
        return 1
    print(f"DOT-граф сохранён: {dot_file}")
    print(f"Изображение сохранено: {settings.image_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

