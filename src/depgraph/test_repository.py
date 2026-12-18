"""Локальный JSON-репозиторий для демонстрации алгоритмов."""

import json
import re
from pathlib import Path

from .requirements import Requirement


def unique_nodes(pairs):
    """Отклонить повторное описание узла, которое JSON обычно перезапишет."""
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"повторное описание пакета: {name}")
        result[name] = value
    return result


class TestRepository:
    """Проверенный граф с именами из заглавных латинских букв."""

    def __init__(self, filename):
        """Прочитать граф и проверить ссылки, типы и имена всех узлов."""
        source = Path(filename).read_text(encoding="utf-8-sig")
        graph = json.loads(source, object_pairs_hook=unique_nodes)
        if not isinstance(graph, dict) or not graph:
            raise ValueError("тестовый репозиторий должен быть объектом JSON")
        for name, dependencies in graph.items():
            self.validate_node(name, dependencies)
        unknown = {item for deps in graph.values() for item in deps} - set(
            graph)
        if unknown:
            raise ValueError("не описаны пакеты: " + ", ".join(sorted(unknown)))
        self.graph = graph
        self.versions = {}

    @staticmethod
    def validate_node(name, dependencies):
        """Проверить одну запись тестового графа."""
        if not re.fullmatch(r"[A-Z]+", name):
            raise ValueError(f"неверное тестовое имя: {name}")
        if not isinstance(dependencies, list):
            raise ValueError(f"зависимости {name} должны быть списком")
        if any(not isinstance(item, str) or not re.fullmatch(r"[A-Z]+", item)
               for item in dependencies):
            raise ValueError(f"неверная зависимость узла {name}")

    def dependencies(self, name, extras=frozenset()):
        """Вернуть требования локального графа, сохраняя регистр."""
        if name not in self.graph:
            raise ValueError(f"пакет {name} не найден в тестовом репозитории")
        return [Requirement(item, frozenset(), "", "")
                for item in sorted(set(self.graph[name]))]
