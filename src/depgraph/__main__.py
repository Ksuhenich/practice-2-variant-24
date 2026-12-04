"""Точка входа CLI."""

import sys
import json

from .config import parse_args
from .repository import PyPIRepository
from .requirements import normalize
from .test_repository import TestRepository
from .graph import analyze, build_graph, installation_order
from .visualization import plantuml, render


def print_direct(repository, root, exclude):
    """Напечатать прямые зависимости после применения фильтра."""
    if exclude and exclude.casefold() in root.casefold():
        raise ValueError("корневой пакет исключен фильтром")
    dependencies = repository.dependencies(root)
    names = [item.name + item.specifier for item in dependencies
             if not exclude or exclude.casefold() not in item.name.casefold()]
    print("\n".join(names) if names else "Прямых зависимостей нет.")


def execute(args):
    """Загрузить данные и выполнить содержательную операцию."""
    repository = (TestRepository(args.repository) if args.test_mode else
                  PyPIRepository(args.repository, args.timeout))
    root = args.package if args.test_mode else normalize(args.package)
    if args.action == "direct":
        print_direct(repository, root, args.exclude)
        return 0
    graph = build_graph(repository, root, args.exclude, args.max_nodes)
    result = analyze(graph, root)
    if args.action == "order":
        print(" -> ".join(installation_order(result)))
        return 0
    if args.action == "visualize":
        render(plantuml(result, root, repository.versions), args)
    else:
        print(json.dumps(graph, ensure_ascii=False, indent=2))
    for cycle in result.cycles:
        print("Цикл: " + " -> ".join(cycle), file=sys.stderr)
    return 0


def main(argv=None):
    """Выполнить выбранную операцию и вернуть код завершения."""
    args = parse_args(argv)
    if args.action == "config":
        for key, value in vars(args).items():
            print(f"{key}={value}")
        return 0
    try:
        return execute(args)
    except (ValueError, OSError, RecursionError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
