"""Получение JSON-метаданных через стандартную библиотеку Python."""

import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from .requirements import normalize, parse_requirement

MAX_RESPONSE = 8 * 1024 * 1024
TIMEOUT = 20


def read_url(url, timeout=TIMEOUT):
    """Прочитать ограниченный по объему ответ с понятными ошибками сети."""
    request = Request(url, headers={"User-Agent": "student-depgraph/1.0"})
    try:
        with urlopen(request, timeout=timeout) as response:
            data = response.read(MAX_RESPONSE + 1)
    except HTTPError as error:
        raise ValueError(f"HTTP {error.code}: {url}") from error
    except (URLError, TimeoutError, OSError) as error:
        raise ValueError(f"ошибка сети: {error}") from error
    if len(data) > MAX_RESPONSE:
        raise ValueError("ответ сервера превышает 8 МиБ")
    return data


class PyPIRepository:
    """Кеш метаданных текущих релизов из PyPI-совместимого JSON API."""

    def __init__(self, base_url, timeout=TIMEOUT):
        """Сохранить базовый адрес вида https://pypi.org/pypi."""
        self.base_url = base_url
        self.timeout = timeout
        self.cache = {}
        self.versions = {}
        self.raw = {}

    def dependencies(self, name, extras=frozenset()):
        """Вернуть активные требования, запрашивая пакет только один раз."""
        name = normalize(name)
        if name not in self.cache:
            self.load(name)
        return [item for item in self.cache[name] if item.enabled(extras)]

    def load(self, name):
        """Самостоятельно извлечь info.requires_dist из JSON API."""
        url = f"{self.base_url}/{quote(name, safe='')}/json"
        try:
            document = json.loads(read_url(url, self.timeout))
            if not isinstance(document, dict):
                raise ValueError(f"ожидается объект JSON: {name}")
            info = document["info"]
            if not isinstance(info, dict):
                raise ValueError(f"info должен быть объектом: {name}")
            records = info.get("requires_dist") or []
            if not isinstance(records, list):
                raise ValueError("requires_dist должен быть списком")
            self.cache[name] = [parse_requirement(item) for item in records]
            self.versions[name] = str(info["version"])
            self.raw[name] = {"info": info}
        except (KeyError, TypeError, UnicodeError) as error:
            raise ValueError(f"неверные метаданные пакета {name}") from error
