"""Выделение имени, extras, ограничений версий и маркера Requires-Dist."""

import re
from dataclasses import dataclass

from .markers import active

PATTERN = re.compile(
    r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)"
    r"\s*(?:\[([A-Za-z0-9._, -]+)\])?\s*(.*)$"
)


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


def parse_requirement(source):
    """Разобрать обычную именованную зависимость; URL отклоняются явно."""
    if not isinstance(source, str):
        raise ValueError("Requires-Dist должен быть строкой")
    head, _, marker = source.partition(";")
    match = PATTERN.fullmatch(head)
    if not match:
        raise ValueError(f"неверный Requires-Dist: {source}")
    name, extra_text, specifier = match.groups()
    specifier = specifier.strip().strip("()").strip()
    if "@" in specifier:
        raise ValueError("прямые URL-зависимости не поддерживаются")
    if specifier and not re.fullmatch(r"[<>=!~0-9A-Za-z.*+, _-]+", specifier):
        raise ValueError(f"неподдерживаемое ограничение: {specifier}")
    extras = frozenset(normalize(item.strip())
                       for item in (extra_text or "").split(",")
                       if item.strip())
    return Requirement(normalize(name), extras, specifier, marker.strip())
