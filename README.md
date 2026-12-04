# Практическая работа №2. Граф зависимостей Python-пакетов

Для поэтапной проверки используйте
[audited-stages](https://github.com/Ksuhenich/practice-2-variant-24/tree/audited-stages).
В этой ветке ровно пять последовательных коммитов второй практики.
Каждый отдельно проверен по ограничениям сложности и оформления.
Проверенные снимки: `audit-stage-1` … `audit-stage-5`.
Старые хеши из прежней истории сохраняют старый код и могут повторить
замечания валидатора; для повторной сдачи нужна указанная ветка.

Половинкина Ксения, ИКБО-62-25, №24. Практическая работа, вариант 24.

Реализованы все пять этапов. Приложение строит граф актуальных релизов
Python-пакетов по PyPI JSON API. В рабочем коде только стандартная
библиотека: без pip, packaging, requests и средств извлечения зависимостей.
PlantUML используется исключительно для рисования уже построенного графа.

Исправления замечаний и результаты проверки: [VALIDATION](docs/VALIDATION.md).
Актуальные версии этапов: `audit-stage-1` … `audit-stage-5`.
Для проверки отдельных этапов используйте эти ветки: исторические коммиты
этапов 2–4 сохраняют прежние нарушения. Финальная версия — `main`.

## Быстрый запуск

1. Установить Python 3.10 или новее. Установка библиотек не требуется.
2. Открыть терминал в папке проекта.
3. Выполнить команды:

```bat
run.bat --package A --test-mode --repository examples/diamond.json --action order
run.bat --package requests --output build/requests
tests.bat
```

Вторая команда сохраняет .puml и .png, затем открывает картинку.
Нужен интернет для PyPI и публичного сервера PlantUML.
`demo.bat` открывает три готовых изображения из `build/` без интернета.
Если изображения еще не созданы, он строит их через сеть.

Linux/macOS: вместо `run.bat` использовать `sh run.sh`.
Тесты: `PYTHONPATH=src python3 -m unittest discover -s tests -v`.
Сборка не нужна; исходники запускаются непосредственно.
Можно задать переменную `PYTHON_EXE` с путем к нужному Python.

## Все настройки

| Опция | По умолчанию | Назначение |
| --- | --- | --- |
| `--package` | обязательна | Имя корневого пакета без extras и версии |
| `--repository` | `https://pypi.org/pypi` | База JSON API или локальный файл |
| `--test-mode` | выключен | Читать JSON-граф с именами A-Z |
| `--filter` | пустая строка | Исключить имена с подстрокой без учета регистра |
| `--action` | `visualize` | config, direct, graph, order, visualize |
| `--output` | `build/graph` | Префикс файлов, без расширения |
| `--no-open` | выключен | Сохранить изображение без открытия |
| `--timeout` | `20` | Положительный тайм-аут запроса в секундах |
| `--max-nodes` | `1000` | Положительный предел числа узлов |
| `--plantuml-server` | `https://www.plantuml.com/plantuml` | Сервер рендера |
| `--plantuml-jar` | не задан | Локальный JAR вместо сервера |

В `--repository` нужен PyPI-совместимый JSON API, а не `/simple` и не
веб-страница проекта: приложение добавляет `/<имя>/json`.
Параметры с пробелами в пути нужно заключать в кавычки.
Для локального рендера нужны Java, PlantUML JAR и Graphviz:

```bat
run.bat --package A --test-mode --repository examples/cycle.json --plantuml-jar C:/tools/plantuml.jar
```

Сервер получает текст диаграммы с именами пакетов. Локальный JAR позволяет
рисовать тестовые графы без передачи данных серверу.
При недоступности рендера файл .puml сохраняется для повторного рендера.
Коды завершения: 0 — успех; 1 — ошибка данных, сети или операции;
2 — ошибка аргументов. `--help` выводит справку и завершает работу с кодом 0.

## Этап 1

Минимальный CLI: проверка параметров и вывод ключ-значение.
Python 3.10+; внешние библиотеки не нужны.

```bat
run.bat --package requests --action config
set PYTHONPATH=src
python -m unittest discover -s tests -v
```

Опции: `--package`, `--repository`, `--test-mode`, `--filter`, `--action`.
Без `--test-mode` адрес должен быть HTTP(S), с ним нужен существующий файл.
Тестовые имена содержат только заглавные латинские буквы.
Неверные параметры дают сообщение и код выхода 2.

## Этап 2

`run.bat --package requests --action direct` читает `info.requires_dist`
из PyPI JSON API стандартной библиотекой. pip, packaging и готовые
библиотеки получения зависимостей в приложении не используются.
Маркеры окружения вычисляются для текущего Python, необязательные extras
без запроса не включаются. Ограничения версий сохраняются, но подбор
совместимого набора версий не производится: анализируется текущий
релиз каждого проекта. Сложные версии маркеров и прямые URL дают ошибку.

## Этап 3

```bat
run.bat --package A --test-mode --repository examples/diamond.json
run.bat --package A --test-mode --repository examples/cycle.json
run.bat --package A --test-mode --repository examples/diamond.json --filter B
```

Файл репозитория: объект JSON `{"A": ["B"], "B": []}`. Каждый пакет,
включая листья, должен быть явно описан. Допускаются имена A-Z.
Фильтр регистронезависимый: исключает узел и обход его зависимостей.
Если отфильтрован корень, программа сообщает об ошибке.
Граф собирается DFS с явным стеком, без рекурсии. Отдельный итеративный
DFS с тремя состояниями вершин выявляет обратные ребра и циклы.
Ограничение по умолчанию: 1000 вершин. При циклах граф выводится целиком.

## Этап 4

```bat
run.bat --package A --test-mode --repository examples/diamond.json --action order
run.bat --package A --test-mode --repository examples/cycle.json --action order
run.bat --package requests --action order
```

Ромб: `D -> B -> C -> A`. При циклах топологический порядок невозможен,
поэтому режим order завершается с ошибкой и перечисляет найденные циклы.
Это порядок установки/загрузки зависимостей перед потребителями, а не
хронология сетевого скачивания. pip может скачивать метаданные раньше
и параллельно; его установка независимых узлов может иметь иной порядок.

## Этап 5

```bat
run.bat --package requests --output build/requests
run.bat --package flask --output build/flask
run.bat --package build --output build/build
run.bat --package A --test-mode --repository examples/cycle.json --output build/cycle
```

Направление A -> B означает «A зависит от B». Корень выделен голубым,
ребра найденных циклов — красным. Один пакет представлен одним узлом.
Версии подписаны для реальных пакетов. Изображение открывается штатным
просмотрщиком через webbrowser; в среде без GUI используйте `--no-open`.
Готовые текстовые диаграммы трех пакетов находятся в `examples/*.puml`.
PNG из `build/` исключены из Git как бинарные артефакты.

## Структура и алгоритм

| Модуль | Основные функции |
| --- | --- |
| `config.py` | parser, parse_args, http_url, validate_extra: параметры |
| `repository.py` | read_url, PyPIRepository.dependencies/load: JSON API, кеш |
| `requirements.py` | normalize, parse_requirement, Requirement.enabled |
| `markers.py` | environment, active, MarkerParser: условия Requires-Dist |
| `test_repository.py` | TestRepository.dependencies: проверенный JSON-граф |
| `graph.py` | build_graph, analyze, installation_order: итеративный DFS |
| `visualization.py` | plantuml, encode, local_png, render: текст и изображение |
| `__main__.py` | main, execute: выбор операции, вывод и обработка ошибок |

`build_graph` использует стек пар «имя, extras». Повторно прочитанные
метаданные кешируются. Если новая ветвь запросила дополнительные extras,
зависимости узла пересчитываются. Отфильтрованные ветви не загружаются.
`analyze` хранит явный стек итераторов и состояния «не посещена»,
«в стеке», «завершена». Ребро в текущий стек выявляет цикл.
Порядок завершения DFS дает зависимости раньше потребителей.
Рекурсия используется только в разборе скобок маркера, не в обходе графа.
Для фиксированного набора активных требований обход — O(V + E),
дополнительно тратится время на сохранение путей найденных циклов.

## Границы реализации

- Это визуализатор актуальных метаданных, а не установщик или resolver pip.
- Ограничения версий сохраняются в Requirements, но не согласуются между
  пакетами. Requires-Python и доступность wheel не определяют выбор версии.
- Базовые маркеры окружения, and/or, скобки, in/not in, сравнения обычных
  числовых версий, == с `.*` и ~= поддержаны. Полного PEP 440 нет:
  pre/dev/post/local-версии в маркерах вызывают явную ошибку.
- Запрашиваемые зависимостями extras объединяются; корневые extras
  отдельной опцией не выбираются. Прямые URL/VCS-зависимости отклоняются.
- URL репозитория должен поддерживать PyPI JSON API, простой HTML-index
  и отдельные архивы wheel не читаются.
- Метаданные и сравнения зафиксированы на 14.11.2026; актуальные релизы
  и графы со временем могут измениться.

## Проверка и защита

В `docs/DEMONSTRATION.md` — фактические запуски и ошибки параметров.
В `docs/ORDER_COMPARISON.md` — сравнение порядка установки с pip.
В `docs/VISUAL_COMPARISON.md` — сравнение ребер и объяснение выбора эталона.
В `docs/DEFENSE.md` — краткое объяснение для защиты.
В `docs/evidence/` — логи, версии и сокращенные снимки метаданных.

## Публикация

Работа №2 размещена в отдельном репозитории
[Ksuhenich/practice-2-variant-24](https://github.com/Ksuhenich/practice-2-variant-24).
Готовая работа находится в `main` и `audited-stages`;
исправленные этапы — в `audit-stage-1` … `audit-stage-5`.
История пяти этапов второй работы сохранена.

```sh
git clone --branch audited-stages https://github.com/Ksuhenich/practice-2-variant-24.git
cd practice-2-variant-24
```

При клонировании история загружается автоматически.
`.gitignore` исключает изображения, кеши и архивы.

## Расширенная проверка 18.12.2026

43 автоматических теста проходят. Один из тестов проверяет 150 случайных
графов: достижимость сверяется отдельным обходом, циклы и порядок -
независимым алгоритмом Кана. Проверены Radon и McCabe <=10, PEP8 и имена
через Flake8 с pep8-naming. В коде и тестах Python-строки <=80 символов,
функции <=40 строк, аргументы <=7. Инструменты проверки не входят
в зависимости приложения. Валидатор преподавателя недоступен.

Исправлены обработка плохих URL/обрывов HTTP, атомарность кеша при
ошибках метаданных, валидация имен/extras/ограничений Requires-Dist,
нормализация extras, сравнения версий с нулевыми компонентами и
повторяющиеся ключи тестового JSON. Некорректные escape-последовательности
маркеров дают управляемую ошибку. В direct исключенный корень отклоняется.

Выполнены живые запросы PyPI и рендер PNG для requests, Flask и build;
проверен порядок зависимостей и ответ 404 для отсутствующего пакета.
Это не повторное сравнение с pip: историческое сравнение с pip/pipdeptree
от 14.11.2026 сохранено отдельно. Подробности - `docs/AUDIT.md`.

URL принимает ASCII без пробелов и управляющих символов. Unicode-путь
нужно кодировать percent-encoding, международный домен - IDNA/punycode.

Ссылки для повторной сдачи:

- [Этап 1](https://github.com/Ksuhenich/practice-2-variant-24/tree/audit-stage-1)
- [Этап 2](https://github.com/Ksuhenich/practice-2-variant-24/tree/audit-stage-2)
- [Этап 3](https://github.com/Ksuhenich/practice-2-variant-24/tree/audit-stage-3)
- [Этап 4](https://github.com/Ksuhenich/practice-2-variant-24/tree/audit-stage-4)
- [Этап 5](https://github.com/Ksuhenich/practice-2-variant-24/tree/audit-stage-5)

## Источники

- [PyPI JSON API](https://docs.pypi.org/api/json/)
- [Синтаксис зависимостей](https://packaging.python.org/en/latest/specifications/dependency-specifiers/)
- [Порядок установки pip](https://pip.pypa.io/en/stable/cli/pip_install/#installation-order)
- [pip inspect](https://pip.pypa.io/en/stable/cli/pip_inspect/)
- [Кодирование PlantUML](https://plantuml.com/text-encoding)
- [pipdeptree](https://github.com/tox-dev/pipdeptree)
