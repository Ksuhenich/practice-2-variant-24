"""Регрессии ошибочных метаданных, требований и ответов HTTP."""

import json
import unittest
from http.client import IncompleteRead, InvalidURL
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from depgraph.markers import active, environment, version_compare
from depgraph.repository import MAX_RESPONSE, PyPIRepository, read_url
from depgraph.requirements import parse_requirement


class MetadataTests(unittest.TestCase):
    """Кеш атомарен относительно ошибок формата метаданных."""

    def test_bad_fields_leave_cache_empty(self):
        """Повторный запрос после ошибки не использует частичный кеш."""
        cases = [[], {}, {"info": []}, {"info": {"requires_dist": []}},
                 {"info": {"version": None}},
                 {"info": {"version": "1.0", "requires_dist": {}}},
                 {"info": {"version": "1.0", "requires_dist": False}},
                 {"info": {"version": "1.0", "requires_dist": [None]}}]
        for item in cases:
            with self.subTest(item=item):
                repo = PyPIRepository("https://example.org/pypi")
                with patch("depgraph.repository.read_url",
                           return_value=json.dumps(item).encode()):
                    for _ in range(2):
                        with self.assertRaises(ValueError):
                            repo.dependencies("a")
                self.assertEqual((repo.cache, repo.versions, repo.raw),
                                 ({}, {}, {}))

    def test_valid_response_after_failure(self):
        """Следующий корректный ответ восстанавливает работу репозитория."""
        valid = {"info": {"version": "1.0", "requires_dist": None}}
        responses = [b'{"info": {}}', json.dumps(valid).encode()]
        repo = PyPIRepository("https://example.org/pypi")
        with patch("depgraph.repository.read_url", side_effect=responses):
            with self.assertRaises(ValueError):
                repo.dependencies("a")
            self.assertEqual(repo.dependencies("a"), [])
        self.assertEqual(repo.versions, {"a": "1.0"})

    def test_network_errors_are_value_errors(self):
        """Сетевые сбои обрабатываются CLI без аварийного стека."""
        cases = [HTTPError("https://example.org", 404, "missing", {}, None),
                 URLError("offline"), TimeoutError("slow"),
                 InvalidURL("bad"), IncompleteRead(b"partial")]
        for error in cases:
            with self.subTest(error=type(error).__name__):
                with patch("depgraph.repository.urlopen", side_effect=error):
                    with self.assertRaises(ValueError):
                        read_url("https://example.org")

    def test_response_limit(self):
        """Ответ больше лимита не передается в JSON-парсер."""
        with patch("depgraph.repository.urlopen") as opening:
            response = opening.return_value.__enter__.return_value
            response.read.return_value = b"x" * (MAX_RESPONSE + 1)
            with self.assertRaises(ValueError):
                read_url("https://example.org")


class SyntaxEdgeTests(unittest.TestCase):
    """Требования не принимают мусор за ограничение версии."""

    def test_invalid_records(self):
        """Ошибочные имена, extras, скобки и операторы отклоняются."""
        cases = ["pkg garbage", "pkg (>=1", "pkg >=1)", "pkg ===",
                 "pkg >=1,,", "pkg[test,,docs]", "pkg[-x]",
                 "pkg_", "pkg;", "pkg [foo bar]", "pkg()"]
        for value in cases:
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_requirement(value)

    def test_valid_record_forms(self):
        """Сохранены ограничения, пустые extras и одна завершающая запятая."""
        cases = ["pkg", "pkg[]", "pkg[ ]", "pkg[foo-bar,Doc] >=1, <2",
                 "pkg (>=1,)", "pkg==1!2.0+local", "pkg!=1.0.*"]
        for value in cases:
            with self.subTest(value=value):
                self.assertEqual(parse_requirement(value).name, "pkg")

    def test_normalized_extras(self):
        """Регистр, точка, дефис и underscore нормализуются с обеих сторон."""
        self.assertTrue(active("extra == 'Foo_Bar'", {"foo-bar"}))
        self.assertTrue(active("'Foo.Bar' == extra", {"foo_bar"}))
        self.assertFalse(active("extra == 'Foo_Bar'"))

    def test_zero_padded_prefixes(self):
        """Короткий release дополняется нулями также для ~= и wildcard."""
        self.assertTrue(version_compare("3.12", "~=", "3.12.0.0"))
        self.assertTrue(version_compare("3.12", "==", "3.12.0.*"))
        self.assertFalse(version_compare("3.12.1", "==", "3.12.0.*"))
        self.assertFalse(version_compare("3.13", "~=", "3.12.0.0"))

    def test_marker_syntax_errors(self):
        """Неполные выражения и неизвестные имена дают понятную ошибку."""
        cases = ["python_version >=", "(os_name == 'nt'", "unknown == 'x'",
                 "os_name == 'nt' junk", "os_name not 'nt'",
                 "os_name == '\\x'", "os_name == '\\n'"]
        for value in cases:
            with self.subTest(value=value), self.assertRaises(ValueError):
                active(value, values=environment())
