"""Чтение и проверка настроек из INI-файла."""

import configparser
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse


@dataclass
class Settings:
    """Параметры запуска программы."""

    package: str
    repository: str
    test_mode: bool
    version: str
    image_file: Path
    show_install_order: bool


def read_settings(config_path: Path) -> Settings:
    """Читает INI-файл и проверяет все настройки."""
    config_path = config_path.resolve()
    if not config_path.is_file():
        raise ValueError(f"Файл настроек не найден: {config_path}")

    parser = configparser.ConfigParser()
    try:
        parser.read(config_path, encoding="utf-8")
        section = parser["visualizer"] 
        package = section["package"].strip()
        repository = section["repository"].strip()
        test_mode = section.getboolean("test_mode")
        version = section["version"].strip()
        image_name = section["image_file"].strip()
        show_order = section.getboolean("show_install_order")
    except (KeyError, configparser.Error, ValueError) as error:
        raise ValueError(f"Ошибка параметров INI-файла: {error}") from error

    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9+.-]*", package):
        raise ValueError("Имя пакета задано неверно.")
    if not repository:
        raise ValueError("Не указан URL репозитория или файл тестового графа.")
    if not version:
        raise ValueError("Не указана версия пакета.")
    if not image_name.lower().endswith(".png"):
        raise ValueError("Имя изображения должно заканчиваться на .png.")

    if test_mode:
        repository_path = Path(repository)
        if not repository_path.is_absolute():
            repository_path = config_path.parent / repository_path
        if not repository_path.is_file():
            raise ValueError(f"Тестовый файл не найден: {repository_path}")
        repository = str(repository_path.resolve())
    else:
        parsed = urlparse(repository)
        valid_scheme = parsed.scheme in ("http", "https")
        if not valid_scheme or not parsed.netloc:
            message = (
                "URL репозитория должен начинаться с http:// или https://."
            )
            raise ValueError(message)

    image_file = Path(image_name)
    if not image_file.is_absolute():
        image_file = config_path.parent / image_file

    return Settings(
        package=package,
        repository=repository,
        test_mode=test_mode,
        version=version,
        image_file=image_file,
        show_install_order=show_order,
    )

