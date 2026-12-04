# Сравнение визуализации

В pip нет встроенной команды рисования графа. Поэтому для штатной проверки
метаданных применен `pip inspect`, а для независимого дерева установленной
среды — отдельный инструмент pipdeptree. Это сторонний инструмент сравнения;
он не вызывается приложением и не нужен для его работы.

Для каждого корня был создан отдельный venv, установлен закрепленный
корневой релиз и выполнен pip inspect. Затем установлен pipdeptree и
получены его текстовое дерево и JSON-дерево с `--packages <имя>`.
Из JSON-дерева удалены повторные вхождения узлов и собран словарь ребер.
Он сравнен с графом нашего приложения. Результат:

| Пакет | Версия | Узлы | Ребра | Граф совпал |
| --- | --- | --- | --- | --- |
| requests | 2.34.2 | 5 | 4 | да |
| Flask | 3.1.3 | 7 | 8 | да |
| build | 1.6.1 | 4 | 3 | да |

CPython 3.12.14, Windows, 14.11.2026. Снимки версий всех узлов
содержатся в `evidence/comparison.json`. В частности, colorama в build
включена по маркеру Windows; на другой платформе граф может отличаться.

Текстовое дерево дублирует общие зависимости в разных ветках,
а наша диаграмма показывает общий узел один раз. Например, MarkupSafe
нужен непосредственно Flask, а также Jinja2 и Werkzeug. Все три ребра
сохранены, но узел один. Это различие представления, а не состава графа.

Готовые диаграммы:

![requests](../build/requests.png)

![Flask](../build/flask.png)

![build](../build/build.png)

После обычного git clone изображения отсутствуют, поскольку бинарные
артефакты исключены из Git. Их можно получить командами из README.
В поставленном архиве все изображения уже есть.

## Как повторить сравнение

Пример для requests; для Flask и build нужно повторить в отдельных venv
с версиями из таблицы. Команды проверки требуют интернета.

```bat
python -m venv .venv
.venv\Scripts\python -m pip install requests==2.34.2
.venv\Scripts\python -m pip inspect
.venv\Scripts\python -m pip install pipdeptree
.venv\Scripts\python -m pipdeptree --packages requests
.venv\Scripts\python -m pipdeptree --packages requests --json-tree
run.bat --package requests --action graph
```

Файлы `*-inspect.json` сокращены: оставлены версия pip, окружение и поля
name/version/requires_dist из установленной среды. Снимки `*-metadata.json`
содержат только name/version/requires_dist/requires_python из PyPI JSON API.
Описание и прочие поля, не относящиеся к проверке, удалены.
Логи `*-install.txt` и вывод `*-pipdeptree.*` сохранены без преобразования.

Ссылки: https://pip.pypa.io/en/stable/cli/pip_inspect/
и https://github.com/tox-dev/pipdeptree.
