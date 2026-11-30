"""Точка входа программы визуализации зависимостей."""

import argparse
import sys
from pathlib import Path

from config import Settings, read_settings
from dependency_graph import load_test_graph
from repository import direct_dependencies, parse_packages, read_packages_index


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
            graph = load_test_graph(settings.repository)
            dependencies = graph.get(settings.package, [])
        else:
            index_text = read_packages_index(settings.repository)
            records = parse_packages(index_text)
            dependencies = direct_dependencies(
                records, settings.package, settings.version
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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

