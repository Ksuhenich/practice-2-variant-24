"""Разбор и проверка аргументов командной строки."""

import argparse
import re
from pathlib import Path
from urllib.parse import urlsplit

NAME = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?")


def validate_url_text(value):
    """Отклонить пробелы, управляющие символы и неэкранированный Unicode."""
    if not value.isascii() or re.search(r"[\x00-\x20\x7f\\]", value):
        raise ValueError("URL должен быть ASCII без пробелов и backslash")


def http_url(value):
    """Проверить URL и вернуть адрес без завершающего слеша."""
    validate_url_text(value)
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError("ожидается полный HTTP(S)-адрес")
    if parts.query or parts.fragment or parts.username or parts.password:
        raise ValueError("URL не должен содержать пароль, query или fragment")
    try:
        parts.port
    except ValueError as error:
        raise ValueError("некорректный порт URL") from error
    return value.rstrip("/")


def parser():
    """Создать интерфейс приложения."""
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--package", required=True, help="Имя пакета")
    result.add_argument("--repository", default="https://pypi.org/pypi",
                        help="База PyPI JSON API или тестовый JSON-файл")
    result.add_argument("--test-mode", action="store_true")
    result.add_argument("--filter", default="", dest="exclude",
                        help="Исключить имена с этой подстрокой")
    result.add_argument("--action", default="visualize",
                        choices=["config", "direct", "graph", "order",
                                 "visualize"])
    result.add_argument("--output", default="build/graph",
                        help="Префикс выходных .puml и .png")
    result.add_argument("--no-open", action="store_true")
    result.add_argument("--timeout", type=int, default=20)
    result.add_argument("--max-nodes", type=int, default=1000)
    result.add_argument("--plantuml-server",
                        default="https://www.plantuml.com/plantuml")
    result.add_argument("--plantuml-jar", type=Path)
    return result


def validate_extra(args):
    """Проверить ограничения ресурсов и настройки рендерера."""
    if args.timeout <= 0:
        raise ValueError("--timeout должен быть положительным")
    if args.max_nodes <= 0:
        raise ValueError("--max-nodes должен быть положительным")
    if not args.output.strip() or Path(args.output).is_dir():
        raise ValueError("--output должен быть непустым префиксом файла")
    args.plantuml_server = http_url(args.plantuml_server)
    if args.plantuml_jar and not args.plantuml_jar.is_file():
        raise ValueError("--plantuml-jar: файл не найден")


def parse_args(argv=None):
    """Разобрать параметры; ошибки argparse завершают процесс с кодом 2."""
    cli = parser()
    args = cli.parse_args(argv)
    try:
        validate_extra(args)
        if not NAME.fullmatch(args.package):
            raise ValueError("--package: недопустимое имя пакета")
        if args.test_mode:
            if not re.fullmatch(r"[A-Z]+", args.package):
                raise ValueError("--package: в тестовом режиме нужны A-Z")
            if not Path(args.repository).is_file():
                raise ValueError("--repository: тестовый файл не найден")
        else:
            args.repository = http_url(args.repository)
        if args.exclude and not re.fullmatch(r"[A-Za-z0-9._-]+", args.exclude):
            raise ValueError("--filter: допустимы буквы, цифры, . _ -")
    except (ValueError, OSError) as error:
        cli.error(str(error))
    return args
