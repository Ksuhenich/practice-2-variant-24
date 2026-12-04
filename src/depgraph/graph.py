"""Итеративный DFS, фильтрация и обнаружение обратных ребер."""

from dataclasses import dataclass

MAX_NODES = 1000
VISITING = 1
FINISHED = 2


@dataclass
class Analysis:
    """Граф, порядок завершения вершин DFS и найденные циклы."""

    graph: dict
    postorder: list
    cycles: list


def selected_requirements(repository, name, extras, exclude):
    """Выбрать зависимости, которые не исключены фильтром."""
    requirements = repository.dependencies(name, extras)
    return [item for item in requirements if not exclude
            or exclude.casefold() not in item.name.casefold()]


def already_expanded(expanded, name, extras):
    """Не раскрывать узел повторно без новых запрошенных extras."""
    return name in expanded and extras <= expanded[name]


def build_graph(repository, root, exclude="", max_nodes=MAX_NODES):
    """Построить достижимый граф стеком DFS, объединяя запрошенные extras."""
    if exclude and exclude.casefold() in root.casefold():
        raise ValueError("корневой пакет исключен фильтром")
    graph, expanded, requested = {}, {}, {}
    stack = [(root, frozenset())]
    while stack:
        name, extras = stack.pop()
        extras = frozenset(requested.get(name, frozenset()) | extras)
        requested[name] = extras
        if already_expanded(expanded, name, extras):
            continue
        if name not in graph and len(graph) >= max_nodes:
            raise ValueError(f"превышен предел узлов: {max_nodes}")
        expanded[name] = extras
        requirements = selected_requirements(repository, name, extras, exclude)
        graph[name] = sorted({item.name for item in requirements})
        for item in reversed(requirements):
            stack.append((item.name, item.extras))
    return graph


def analyze(graph, root):
    """Обойти граф явным стеком итераторов и сохранить найденные циклы."""
    states = {root: VISITING}
    postorder, cycles, path = [], [], [root]
    positions = {root: 0}
    stack = [(root, iter(graph[root]))]
    while stack:
        name, children = stack[-1]
        child = next(children, None)
        if child is None:
            states[name] = FINISHED
            postorder.append(name)
            stack.pop()
            path.pop()
            del positions[name]
        elif states.get(child) == VISITING:
            cycles.append(path[positions[child]:] + [child])
        elif child not in states:
            states[child] = VISITING
            positions[child] = len(path)
            path.append(child)
            stack.append((child, iter(graph[child])))
    return Analysis(graph, postorder, cycles)


def installation_order(result):
    """Вернуть зависимости перед потребителями; для циклов порядка нет."""
    if result.cycles:
        description = "; ".join(" -> ".join(cycle) for cycle in result.cycles)
        raise ValueError("порядок загрузки невозможен: циклы " + description)
    return result.postorder
