"""Граничные случаи проверки URL без сетевых обращений."""

import contextlib
import io
import unittest

from depgraph.config import http_url, parse_args


class UrlTests(unittest.TestCase):
    """Поврежденные URL отклоняются до начала загрузки."""

    def test_bad_urls(self):
        """Не допускать управляющие символы, пробелы, пароль и плохой порт."""
        cases = ["https://bad host/pypi", "https://example.org/a\nb",
                 "https://example.org/\x00", "https://пример.рф/pypi",
                 "https://example.org\\path", "https://example.org:bad",
                 "https://example.org:99999", "https://user:pass@host",
                 "https://example.org/path?query=1", "https://[broken"]
        for value in cases:
            with self.subTest(value=value), self.assertRaises(ValueError):
                http_url(value)

    def test_good_urls(self):
        """Допускаются HTTPS, IPv6, порт и percent-encoding пути."""
        cases = ["https://pypi.org/pypi", "http://localhost:8000/pypi",
                 "http://[::1]:8000/pypi", "https://host/a%20b"]
        for value in cases:
            with self.subTest(value=value):
                self.assertEqual(http_url(value + "/"), value)

    def test_bad_url_has_argument_exit_code(self):
        """Ошибка URL в CLI имеет код 2 и не сопровождается traceback."""
        with contextlib.redirect_stderr(io.StringIO()) as output:
            with self.assertRaises(SystemExit) as result:
                parse_args(["--package", "x", "--repository", "http://a b"])
        self.assertEqual(result.exception.code, 2)
        self.assertNotIn("Traceback", output.getvalue())
