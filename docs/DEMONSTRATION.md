# Фактические демонстрационные запуски

14.11.2026, Windows, Python 3.12.14. Запуск через модуль Python;
run.bat вызывает тот же модуль. Для ошибок аргументов ниже
показана последняя строка stderr (повторяющаяся справка опущена).
Все коды завершения получены при выполнении команд.

```text
> run.bat --package A --action config --test-mode --repository examples/diamond.json
package=A
repository=examples/diamond.json
test_mode=True
exclude=
action=config
output=build/graph
no_open=False
timeout=20
max_nodes=1000
plantuml_server=https://www.plantuml.com/plantuml
plantuml_jar=None
Код выхода: 0
```

```text
> run.bat --package "bad name"
__main__.py: error: --package: недопустимое имя пакета
Код выхода: 2
```

```text
> run.bat --package A --repository ftp://example.org
__main__.py: error: ожидается полный HTTP(S)-адрес
Код выхода: 2
```

```text
> run.bat --package A --test-mode yes
__main__.py: error: unrecognized arguments: yes
Код выхода: 2
```

```text
> run.bat --package A --test-mode --repository missing.json
__main__.py: error: --repository: тестовый файл не найден
Код выхода: 2
```

```text
> run.bat --package A --filter a/b
__main__.py: error: --filter: допустимы буквы, цифры, . _ -
Код выхода: 2
```

```text
> run.bat --package A --timeout 0
__main__.py: error: --timeout должен быть положительным
Код выхода: 2
```

```text
> run.bat --package A --max-nodes -1
__main__.py: error: --max-nodes должен быть положительным
Код выхода: 2
```

```text
> run.bat --package A --output ""
__main__.py: error: --output должен быть непустым префиксом файла
Код выхода: 2
```

```text
> run.bat --package A --plantuml-server bad
__main__.py: error: ожидается полный HTTP(S)-адрес
Код выхода: 2
```

```text
> run.bat --package A --plantuml-jar missing.jar
__main__.py: error: --plantuml-jar: файл не найден
Код выхода: 2
```

```text
> run.bat --package A --action unknown
__main__.py: error: argument --action: invalid choice: 'unknown' (choose from config, direct, graph, order, visualize)
Код выхода: 2
```

```text
> run.bat --package A --no-open yes
__main__.py: error: unrecognized arguments: yes
Код выхода: 2
```

```text
> run.bat --package A --test-mode --repository examples/diamond.json --action graph
{
  "A": [
    "B",
    "C"
  ],
  "B": [
    "D"
  ],
  "D": [],
  "C": [
    "D"
  ]
}
Код выхода: 0
```

```text
> run.bat --package A --test-mode --repository examples/diamond.json --action order
D -> B -> C -> A
Код выхода: 0
```

```text
> run.bat --package A --test-mode --repository examples/cycle.json --action graph
{
  "A": [
    "B"
  ],
  "B": [
    "C"
  ],
  "C": [
    "A",
    "D"
  ],
  "D": []
}
Цикл: A -> B -> C -> A
Код выхода: 0
```

```text
> run.bat --package A --test-mode --repository examples/cycle.json --action order
Ошибка: порядок загрузки невозможен: циклы A -> B -> C -> A
Код выхода: 1
```

```text
> run.bat --package A --test-mode --repository examples/self_loop.json --action graph
{
  "A": [
    "A"
  ]
}
Цикл: A -> A
Код выхода: 0
```

```text
> run.bat --package A --test-mode --repository examples/self_loop.json --action order
Ошибка: порядок загрузки невозможен: циклы A -> A
Код выхода: 1
```

```text
> run.bat --package A --test-mode --repository examples/leaf.json --action graph
{
  "A": []
}
Код выхода: 0
```

```text
> run.bat --package A --test-mode --repository examples/leaf.json --action order
A
Код выхода: 0
```

```text
> run.bat --package A --test-mode --repository examples/diamond.json --action graph --filter B
{
  "A": [
    "C"
  ],
  "C": [
    "D"
  ],
  "D": []
}
Код выхода: 0
```

```text
> run.bat --package requests --action direct
charset-normalizer<4,>=2
idna<4,>=2.5
urllib3<3,>=1.26
certifi>=2023.5.7
Код выхода: 0
```
