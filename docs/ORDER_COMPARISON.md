# Сравнение порядка загрузки с pip

Дата: 14.11.2026. Windows, CPython 3.12.14. Корневые версии
закреплены в командах установки. Использованы отдельные venv.

Для сравнения взята строка `Installing collected packages` из
реального запуска pip install. pip вызывается только для проверки;
приложение получает зависимости самостоятельно через JSON API.

## requests

Версии: requests=2.34.2, charset-normalizer=3.5.2, idna=3.20, urllib3=2.8.0, certifi=2026.10.23.

Наш DFS: `certifi -> charset-normalizer -> idna -> urllib3 -> requests`.

pip install: `urllib3 -> idna -> charset-normalizer -> certifi -> requests`.

Проверка каждого ребра: зависимость установлена до потребителя.
Результат: успешно.

## flask

Версии: flask=3.1.3, blinker=1.9.0, click=8.5.1, itsdangerous=2.2.0, jinja2=3.1.6, markupsafe=3.0.4, werkzeug=3.1.9.

Наш DFS: `blinker -> click -> itsdangerous -> markupsafe -> jinja2 -> werkzeug -> flask`.

pip install: `markupsafe -> itsdangerous -> click -> blinker -> werkzeug -> jinja2 -> flask`.

Проверка каждого ребра: зависимость установлена до потребителя.
Результат: успешно.

## build

Версии: build=1.6.1, packaging=26.3, pyproject-hooks=1.3.3, colorama=0.4.6.

Наш DFS: `colorama -> packaging -> pyproject-hooks -> build`.

pip install: `pyproject-hooks -> packaging -> colorama -> build`.

Проверка каждого ребра: зависимость установлена до потребителя.
Результат: успешно.

## Объяснение

В этих примерах наборы узлов и ребер совпали. Различный порядок
независимых вершин допустим: топологический порядок не единственен.
Наш DFS обходит соседей по алфавиту; pip использует собственные
правила обхода. Например, несколько листьев requests допускают
любую взаимную перестановку перед requests.

Цикл A -> B -> C -> A: строгого порядка нет; наш режим order
возвращает ошибку. pip может разорвать цикл своим порядком установки,
но это не топологическая сортировка исходного графа.

В общем случае pip подбирает совместимые версии и учитывает
Requires-Python, ограничения платформы, наличие дистрибутивов.
Приложение показывает актуальный релиз каждого проекта, не решает
задачу согласования версий и не гарантирует устанавливаемость.

Порядок установки не равен порядку сетевого скачивания архивов.

Источник правил порядка pip:
https://pip.pypa.io/en/stable/cli/pip_install/#installation-order

Логи: `evidence/*-install.txt`. Проверенные порядки и версии:
`evidence/comparison.json`.
