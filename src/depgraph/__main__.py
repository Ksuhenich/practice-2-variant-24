"""Точка входа CLI."""

import sys

from .config import parse_args
from .repository import PyPIRepository


def main(argv=None):
    """Выполнить выбранную операцию и вернуть код завершения."""
    args = parse_args(argv)
    if args.action == "config":
        for key, value in vars(args).items():
            print(f"{key}={value}")
        return 0
    try:
        if args.test_mode:
            raise ValueError("тестовый граф будет реализован на этапе 3")
        repository = PyPIRepository(args.repository)
        dependencies = repository.dependencies(args.package)
        for item in dependencies:
            print(item.name + item.specifier)
        if not dependencies:
            print("Прямых зависимостей нет.")
    except (ValueError, OSError, RecursionError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
