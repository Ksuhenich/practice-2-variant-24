"""Проверки PlantUML, рендеринга и интерфейса без сетевых запросов."""

import base64
import contextlib
import io
import tempfile
import unittest
import zlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from depgraph.__main__ import main
from depgraph.graph import analyze
from depgraph.visualization import (
    PLANTUML, STANDARD, PNG_SIGNATURE, encode, plantuml, render,
)

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class VisualizationTests(unittest.TestCase):
    """Текст диаграммы, кодирование и выходные файлы."""

    def test_edges_and_leaf(self):
        """Узлы и ребра присутствуют, в том числе у графа без ребер."""
        source = plantuml(analyze({"A": ["B"], "B": []}, "A"), "A")
        self.assertIn("n0 --> n1", source)
        self.assertIn('component "A"', source)
        leaf = plantuml(analyze({"A": []}, "A"), "A")
        self.assertIn('component "A"', leaf)
        self.assertIn("@enduml", leaf)

    def test_cycle_color(self):
        """Циклические ребра получают заметный цвет."""
        source = plantuml(analyze({"A": ["A"]}, "A"), "A")
        self.assertIn("n0 -[#D33D4A]-> n0", source)

    def test_encoding_roundtrip(self):
        """URL-кодирование сохраняет исходный текст, включая Unicode."""
        source = "@startuml\ntitle Граф\nA --> B\n@enduml"
        encoded = encode(source)
        standard = encoded.translate(str.maketrans(PLANTUML, STANDARD))
        compressed = base64.b64decode(standard + "=" * (-len(standard) % 4))
        self.assertEqual(zlib.decompress(compressed, -15).decode(), source)

    def test_render_files_and_browser(self):
        """Результат сохраняется и передается просмотрщику."""
        with tempfile.TemporaryDirectory() as directory:
            args = SimpleNamespace(output=str(Path(directory) / "graph"),
                                   plantuml_jar=None, timeout=20,
                                   plantuml_server="https://example.org",
                                   no_open=False)
            with patch("depgraph.visualization.read_url",
                       return_value=PNG_SIGNATURE + b"test"):
                with patch("depgraph.visualization.webbrowser.open") as show:
                    with contextlib.redirect_stdout(io.StringIO()):
                        path = render("@startuml\n@enduml", args)
                    self.assertTrue(path.is_file())
                    self.assertTrue(path.with_suffix(".puml").is_file())
                    show.assert_called_once()

    def test_cli_order_and_errors(self):
        """Реальный CLI: ромб успешен, цикл возвращает код ошибки."""
        base = ["--package", "A", "--test-mode", "--action", "order",
                "--repository"]
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(base + [str(EXAMPLES / "diamond.json")]), 0)
        self.assertIn("D -> B -> C -> A", output.getvalue())
        with contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(main(base + [str(EXAMPLES / "cycle.json")]), 1)
        self.assertIn("циклы", errors.getvalue())

    def test_renderer_error_keeps_source(self):
        """При сбое сервиса исходный PlantUML остается доступным."""
        with tempfile.TemporaryDirectory() as directory:
            args = SimpleNamespace(output=str(Path(directory) / "graph"),
                                   plantuml_jar=None, timeout=20,
                                   plantuml_server="https://example.org",
                                   no_open=True)
            with patch("depgraph.visualization.read_url", return_value=b"bad"):
                with self.assertRaises(ValueError):
                    render("@startuml\n@enduml", args)
            self.assertTrue(Path(args.output + ".puml").is_file())
            self.assertFalse(Path(args.output + ".png").exists())

    def test_direct_filter_rejects_root(self):
        """direct отклоняет корень, исключенный пользовательским фильтром."""
        arguments = ["--package", "A", "--test-mode", "--action", "direct",
                     "--repository", str(EXAMPLES / "diamond.json"),
                     "--filter", "a"]
        with contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(main(arguments), 1)
        self.assertIn("корневой пакет", errors.getvalue())

    def test_local_renderer_timeout_and_missing_java(self):
        """Недоступная Java и тайм-аут не дают необработанный traceback."""
        from subprocess import TimeoutExpired
        from depgraph.visualization import local_png

        for error in [OSError("missing Java"), TimeoutExpired("java", 1)]:
            with self.subTest(error=type(error).__name__):
                with patch("depgraph.visualization.subprocess.run",
                           side_effect=error):
                    with self.assertRaises(ValueError):
                        local_png("@startuml\n@enduml", "plantuml.jar", 1)
