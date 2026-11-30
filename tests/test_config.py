"""Проверки чтения конфигурации."""

import tempfile
import unittest
from pathlib import Path

from src.config import read_settings


class ConfigTests(unittest.TestCase):
    """Проверяет обязательные настройки приложения."""

    def test_reads_valid_settings(self) -> None:
        """Читает настройки и относительный путь к тестовому файлу."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "graph.txt").write_text("A -> B\n", encoding="utf-8")
            config = root / "config.ini"
            config.write_text(
                "[visualizer]\n"
                "package = A\n"
                "repository = graph.txt\n"
                "test_mode = true\n"
                "version = 1\n"
                "image_file = result.png\n"
                "show_install_order = false\n",
                encoding="utf-8",
            )

            settings = read_settings(config)

            self.assertEqual(settings.package, "A")
            self.assertTrue(settings.test_mode)
            self.assertEqual(settings.image_file.name, "result.png")

    def test_rejects_non_png_image(self) -> None:
        """Сообщает об ошибке для имени изображения другого формата."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "graph.txt").write_text("A -> B\n", encoding="utf-8")
            config = root / "config.ini"
            config.write_text(
                "[visualizer]\n"
                "package = A\n"
                "repository = graph.txt\n"
                "test_mode = true\n"
                "version = 1\n"
                "image_file = result.jpg\n"
                "show_install_order = false\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "png"):
                read_settings(config)

