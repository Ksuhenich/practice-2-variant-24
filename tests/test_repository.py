"""Проверки метаданных и маркеров без обращения к интернету."""

import json
import unittest
from unittest.mock import patch

from depgraph.markers import active, environment, version_compare
from depgraph.repository import PyPIRepository
from depgraph.requirements import parse_requirement


class RepositoryTests(unittest.TestCase):
    """Чтение прямых зависимостей, кеш и ошибки формата."""

    def test_json_and_cache(self):
        """Повторный запрос не обращается к сети."""
        document = {"info": {"version": "1.0", "requires_dist": [
            "Foo_Bar>=1", "optional; extra == 'test'"]}}
        with patch("depgraph.repository.read_url",
                   return_value=json.dumps(document).encode()) as fetch:
            repo = PyPIRepository("https://example.org/pypi")
            self.assertEqual(repo.dependencies("A")[0].name, "foo-bar")
            self.assertEqual(len(repo.dependencies("A", {"test"})), 2)
            self.assertEqual(fetch.call_count, 1)

    def test_broken_metadata(self):
        """Отсутствующий info дает управляемую ошибку."""
        with patch("depgraph.repository.read_url", return_value=b"{}"):
            with self.assertRaises(ValueError):
                PyPIRepository("https://example.org").dependencies("A")


class RequirementTests(unittest.TestCase):
    """Маркеры окружения, extras и неподдерживаемые зависимости."""

    def test_marker_precedence(self):
        """and вычисляется раньше or, скобки меняют приоритет."""
        values = dict(environment(), python_version="3.12", os_name="nt")
        self.assertTrue(active("python_version >= '3.10'", values=values))
        self.assertFalse(active("python_version < '3.9'", values=values))
        expression = "os_name == 'x' or os_name == 'nt' and extra == 'x'"
        self.assertFalse(active(expression, values=values))
        self.assertTrue(active(expression, {"x"}, values))
        self.assertTrue(active("(os_name == 'nt')", values=values))

    def test_extras_and_names(self):
        """Имя и extras нормализуются; версионное ограничение сохранено."""
        item = parse_requirement("Foo_Bar[test,Doc] (>=1.0); extra == 'x'")
        self.assertEqual(item.name, "foo-bar")
        self.assertEqual(item.extras, {"test", "doc"})
        self.assertFalse(item.enabled())
        self.assertTrue(item.enabled({"x"}))

    def test_invalid_requirements(self):
        """Некорректные данные не исполняются и не игнорируются."""
        for value in [None, "???", "pkg @ https://example.org/pkg.whl"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_requirement(value)
        with self.assertRaises(ValueError):
            active("unknown == 'x'")
        with self.assertRaises(ValueError):
            active("__import__('os')")

    def test_version_operators(self):
        """Совместимые версии, нулевые компоненты, wildcard и включение."""
        values = dict(environment(), python_version="3.12")
        self.assertTrue(active("python_version == '3.12.0'", values=values))
        self.assertTrue(active("python_version ~= '3.12.0'", values=values))
        self.assertTrue(active("python_version == '3.*'", values=values))
        self.assertFalse(active("python_version ~= '3.13'", values=values))
        self.assertTrue(active("os_name in 'nt,posix'", values=values))
        with self.assertRaises(ValueError):
            active("python_version >= '3.12rc1'", values=values)

    def test_compatible_release_boundaries(self):
        """~= дополняет нижнюю границу нулями и ограничивает префикс."""
        self.assertTrue(version_compare("3.12", "~=", "3.12.0"))
        self.assertTrue(version_compare("3.12.9", "~=", "3.12.0"))
        self.assertFalse(version_compare("3.13", "~=", "3.12.0"))
        self.assertFalse(version_compare("3.11.9", "~=", "3.12.0"))
        with self.assertRaises(ValueError):
            version_compare("3.12", "~=", "3")

    def test_wildcard_and_invalid_operator(self):
        """Обе формы wildcard и ошибка оператора сохраняются при разбиении."""
        self.assertTrue(version_compare("3.12.1", "==", "3.12.*"))
        self.assertFalse(version_compare("3.12.1", "!=", "3.12.*"))
        self.assertTrue(version_compare("3.13", "!=", "3.12.*"))
        with self.assertRaises(ValueError):
            version_compare("3.12", "unsupported", "3.12")
