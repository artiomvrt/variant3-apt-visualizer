"""Проверки текстовой диаграммы Graphviz."""

import unittest

from src.visualizer import graph_to_dot


class VisualizerTests(unittest.TestCase):
    """Проверяет рёбра и изолированные узлы диаграммы."""

    def test_writes_edges_and_leaf_nodes(self) -> None:
        """Создаёт DOT-текст для узла с зависимостью и листа."""
        dot = graph_to_dot({"A": ["B"], "B": []})

        self.assertIn('"A" -> "B";', dot)
        self.assertIn('"B";', dot)

