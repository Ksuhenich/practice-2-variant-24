"""Проверки пользовательских параметров."""

import contextlib
import io
import unittest

from depgraph.config import parse_args


class ConfigTests(unittest.TestCase):
    """Валидные параметры и ошибки всех обязательных настроек."""

    def test_valid(self):
        """Параметры по умолчанию и фильтр сохраняются."""
        args = parse_args(["--package", "requests", "--filter", "test"])
        self.assertEqual(args.package, "requests")
        self.assertEqual(args.exclude, "test")

    def test_invalid_parameters(self):
        """Ошибки имени, URL, файла, фильтра и режима имеют код 2."""
        cases = [[], ["--package", "bad name"],
                 ["--package", "A", "--repository", "ftp://example.org"],
                 ["--package", "A", "--test-mode"],
                 ["--package", "A", "--filter", "a/b"],
                 ["--package", "A", "--test-mode", "yes"]]
        for arguments in cases:
            with self.subTest(arguments=arguments):
                with contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as error:
                        parse_args(arguments)
                self.assertEqual(error.exception.code, 2)
