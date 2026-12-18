"""Выделение имени, extras, ограничений версий и маркера Requires-Dist."""

import re
from dataclasses import dataclass

from .markers import active

PATTERN = re.compile(
    r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)"
    r"\s*(?:\[([A-Za-z0-9._, -]*)\])?\s*(.*)$"
)
IDENTIFIER = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?")
SPECIFIER = re.compile(r"(===|==|!=|<=|>=|~=|<|>)\s*[A-Za-z0-9][\w.!+*-]*")


def normalize(name):
    """Нормализовать имя проекта согласно правилам PyPI."""
    return re.sub(r"[-_.]+", "-", name).lower()


@dataclass(frozen=True)
class Requirement:
    """Одна запись Requires-Dist без разрешения ограничений версий."""

    name: str
    extras: frozenset
    specifier: str
    marker: str

    def enabled(self, extras=frozenset()):
        """Вычислить маркер для текущего окружения."""
        return active(self.marker, extras)


def parse_specifier(source):
    """Проверить операторы версионных ограничений и парность скобок."""
    source = source.strip()
    if source.startswith("(") and source.endswith(")"):
        source = source[1:-1].strip()
        if not source:
            raise ValueError("пустое ограничение в скобках")
    if not source:
        return source
    if "@" in source:
        raise ValueError("прямые URL-зависимости не поддерживаются")
    parts = source.removesuffix(",").split(",")
    if any(not SPECIFIER.fullmatch(part.strip()) for part in parts):
        raise ValueError(f"неподдерживаемое ограничение: {source}")
    return source


def parse_extras(source):
    """Проверить имена extras, не пропуская пустые элементы списка."""
    if source is None or not source.strip():
        return frozenset()
    items = [item.strip() for item in source.split(",")]
    if any(not IDENTIFIER.fullmatch(item) for item in items):
        raise ValueError(f"неверные extras: {source}")
    return frozenset(normalize(item) for item in items)


def parse_requirement(source):
    """Разобрать обычную именованную зависимость; URL отклоняются явно."""
    if not isinstance(source, str):
        raise ValueError("Requires-Dist должен быть строкой")
    head, _, marker = source.partition(";")
    match = PATTERN.fullmatch(head)
    if not match:
        raise ValueError(f"неверный Requires-Dist: {source}")
    name, extra_text, specifier = match.groups()
    if not IDENTIFIER.fullmatch(name):
        raise ValueError(f"неверное имя зависимости: {name}")
    if ";" in source and not marker.strip():
        raise ValueError("пустой маркер после точки с запятой")
    specifier = parse_specifier(specifier)
    extras = parse_extras(extra_text)
    return Requirement(normalize(name), extras, specifier, marker.strip())
