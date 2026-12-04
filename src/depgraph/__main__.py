"""Точка входа CLI."""

from .config import parse_args


def main(argv=None):
    """Вывести проверенные параметры минимального прототипа."""
    args = parse_args(argv)
    for key, value in vars(args).items():
        print(f"{key}={value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
