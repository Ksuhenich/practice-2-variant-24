"""Граф проверяется на случайных структурах независимым алгоритмом."""

import json
import random
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from depgraph.graph import analyze, build_graph
from depgraph.requirements import Requirement
from depgraph.test_repository import TestRepository

EDGE_PROBABILITY = 0.18


def reference_order(graph):
    """Алгоритм Кана без DFS: зависимости должны устанавливаться первыми."""
    pending = {name: set(children) for name, children in graph.items()}
    order = []
    while pending:
        leaves = sorted(name for name, children in pending.items()
                        if not children)
        if not leaves:
            return None
        for name in leaves:
            del pending[name]
        for children in pending.values():
            children.difference_update(leaves)
        order.extend(leaves)
    return order


class GraphProperties(unittest.TestCase):
    """Независимая проверка достижимости и обработки циклов."""

    def test_random_graphs(self):
        """150 графов, циклы, петли, общие узлы и изолированные вершины."""
        generator = random.Random(24)
        names = list("ABCDEFGH")
        for _ in range(150):
            graph = {name: [other for other in names
                            if generator.random() < EDGE_PROBABILITY]
                     for name in names}
            self.check_graph(graph)

    def check_graph(self, graph):
        """Сверить результат DFS с отдельным обходом ширины и Каном."""
        def dependencies(name, extras=frozenset()):
            """Провайдер требований без сети и файлов."""
            return [Requirement(child, frozenset(), "", "")
                    for child in graph[name]]

        actual = build_graph(SimpleNamespace(dependencies=dependencies), "A")
        reachable, queue = {"A"}, ["A"]
        for name in queue:
            for child in graph[name]:
                if child not in reachable:
                    reachable.add(child)
                    queue.append(child)
        self.assertEqual(set(actual), reachable)
        result = analyze(actual, "A")
        reference = reference_order(actual)
        self.assertEqual(bool(result.cycles), reference is None)
        if reference is not None:
            order = result.postorder
            for name, children in actual.items():
                for child in children:
                    self.assertLess(order.index(child), order.index(name))

    def test_duplicate_nodes_rejected(self):
        """Повторный ключ JSON не может незаметно стереть часть графа."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "graph.json"
            path.write_text('{"A": ["B"], "A": [], "B": []}', "utf-8")
            with self.assertRaises(ValueError):
                TestRepository(path)

    def test_filter_prunes_only_inaccessible_descendants(self):
        """Общая зависимость остается через другую доступную ветку."""
        graph = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "graph.json"
            path.write_text(json.dumps(graph), "utf-8")
            actual = build_graph(TestRepository(path), "A", "B")
        self.assertEqual(set(actual), {"A", "C", "D"})
