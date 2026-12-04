"""Проверки транзитивности, циклов и нерекурсивного обхода."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from depgraph.graph import analyze, build_graph, installation_order
from depgraph.test_repository import TestRepository
from depgraph.requirements import Requirement

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class GraphTests(unittest.TestCase):
    """Граничные случаи и разные формы графов."""

    def test_diamond(self):
        """Общая зависимость единственна, недостижимый X не включен."""
        graph = build_graph(TestRepository(EXAMPLES / "diamond.json"), "A")
        self.assertEqual(set(graph), {"A", "B", "C", "D"})
        self.assertEqual(graph["C"], ["D"])
        self.assertFalse(analyze(graph, "A").cycles)

    def test_filter(self):
        """Отфильтрованная ветка целиком не обходится."""
        repo = TestRepository(EXAMPLES / "diamond.json")
        self.assertNotIn("B", build_graph(repo, "A", "b"))
        self.assertNotIn("D", build_graph(repo, "A", "D"))
        with self.assertRaises(ValueError):
            build_graph(repo, "A", "A")

    def test_cycles(self):
        """Цикл и петля не приводят к бесконечному обходу."""
        for filename in ["cycle.json", "self_loop.json"]:
            repo = TestRepository(EXAMPLES / filename)
            result = analyze(build_graph(repo, "A"), "A")
            self.assertTrue(result.cycles)
            self.assertEqual(result.cycles[0][0], result.cycles[0][-1])

    def test_deep_chain(self):
        """Цепочка длиннее лимита рекурсии обходится явным стеком."""
        size = 2500
        graph = {str(i): [str(i + 1)] for i in range(size)}
        graph[str(size)] = []
        result = analyze(graph, "0")
        self.assertEqual(result.postorder[0], str(size))
        self.assertEqual(len(result.postorder), size + 1)

    def test_installation_order(self):
        """Каждая зависимость предшествует использующему ее пакету."""
        graph = build_graph(TestRepository(EXAMPLES / "diamond.json"), "A")
        order = installation_order(analyze(graph, "A"))
        positions = {name: index for index, name in enumerate(order)}
        for parent, children in graph.items():
            for child in children:
                self.assertLess(positions[child], positions[parent])
        self.assertEqual(order, ["D", "B", "C", "A"])

    def test_cycle_has_no_installation_order(self):
        """Не выдавать произвольный порядок цикла за топологический."""
        repo = TestRepository(EXAMPLES / "cycle.json")
        with self.assertRaises(ValueError):
            installation_order(analyze(build_graph(repo, "A"), "A"))

    def test_missing_node_and_limit(self):
        """Ненайденный корень и слишком большой граф дают ошибку."""
        repo = TestRepository(EXAMPLES / "diamond.json")
        with self.assertRaises(ValueError):
            build_graph(repo, "Z")
        with self.assertRaises(ValueError):
            build_graph(repo, "A", max_nodes=2)

    def test_invalid_test_files(self):
        """Дефектные JSON-графы не принимаются."""
        cases = [{}, {"a": []}, {"A": "B"}, {"A": ["B"]},
                 {"A": [42]}, []]
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "graph.json"
            for graph in cases:
                filename.write_text(json.dumps(graph), encoding="utf-8")
                with self.subTest(graph=graph), self.assertRaises(ValueError):
                    TestRepository(filename)

    def test_propagate_extras(self):
        """Повторно раскрыть пакет при появлении нового extra в другой ветке."""
        def dependencies(name, extras=frozenset()):
            """Вернуть ветви, добавляющие extra после первого обхода B."""
            data = {"A": [("B", set()), ("C", set())],
                    "C": [("B", {"x"})], "B": [], "D": []}
            children = data[name] + ([("D", set())]
                                      if name == "B" and "x" in extras else [])
            return [Requirement(child, frozenset(extra), "", "")
                    for child, extra in children]

        repository = SimpleNamespace(dependencies=dependencies)
        graph = build_graph(repository, "A")
        self.assertEqual(graph["B"], ["D"])
        self.assertEqual(graph["D"], [])
