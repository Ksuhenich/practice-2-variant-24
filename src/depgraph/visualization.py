"""Генерация PlantUML и получение изображения онлайн или локальным JAR."""

import base64
import subprocess
import webbrowser
import zlib
from pathlib import Path

from .repository import read_url

STANDARD = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
PLANTUML = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def node_lines(names, aliases, root, versions):
    """Подготовить объявления узлов с подписями и цветами."""
    lines = []
    for name in names:
        label = name + ("\\n" + versions[name] if name in versions else "")
        label = label.replace('"', "'").replace("\r", "").replace("\n", " ")
        color = " #D8E9FF" if name == root else " #FFFFFF"
        lines.append(f'component "{label}" as {aliases[name]}{color}')
    return lines


def plantuml(result, root, versions=None):
    """Создать безопасные подписи узлов и выделить обратные ребра циклов."""
    versions = versions or {}
    names = sorted(result.graph)
    aliases = {name: f"n{index}" for index, name in enumerate(names)}
    cycle_edges = {edge for cycle in result.cycles
                   for edge in zip(cycle, cycle[1:])}
    lines = ["@startuml", "left to right direction",
             "skinparam backgroundColor #F6F8FC", "skinparam shadowing false",
             "skinparam defaultFontName SansSerif",
             "skinparam componentStyle rectangle",
             "title Python dependency graph: " + root,
             'legend bottom\n  A --> B : A requires B\nendlegend']
    lines.extend(node_lines(names, aliases, root, versions))
    for parent in names:
        for child in result.graph[parent]:
            arrow = "-[#D33D4A]->" if (parent, child) in cycle_edges else "-->"
            lines.append(f"{aliases[parent]} {arrow} {aliases[child]}")
    lines.append("@enduml")
    return "\n".join(lines) + "\n"


def encode(source):
    """Кодировать PlantUML: UTF-8, raw DEFLATE, измененный Base64."""
    compressed = zlib.compress(source.encode("utf-8"))[2:-4]
    encoded = base64.b64encode(compressed).decode("ascii").rstrip("=")
    return encoded.translate(str.maketrans(STANDARD, PLANTUML))


def local_png(source, jar, timeout):
    """Получить PNG из локального PlantUML JAR без вызова shell."""
    command = ["java", "-Djava.awt.headless=true", "-jar", str(jar),
               "-charset", "UTF-8", "-tpng", "-pipe"]
    try:
        result = subprocess.run(command, input=source.encode("utf-8"),
                                capture_output=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ValueError(f"не удалось запустить PlantUML: {error}") from error
    if result.returncode:
        raise ValueError(result.stderr.decode("utf-8", errors="replace"))
    return result.stdout


def render(source, args):
    """Сохранить .puml/.png; по умолчанию показать изображение пользователю."""
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    text_file = Path(str(destination) + ".puml")
    image_file = Path(str(destination) + ".png")
    text_file.write_text(source, encoding="utf-8")
    if args.plantuml_jar:
        data = local_png(source, args.plantuml_jar, args.timeout)
    else:
        url = args.plantuml_server + "/png/" + encode(source)
        data = read_url(url, args.timeout)
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("рендерер вернул не PNG; исходный .puml сохранен")
    image_file.write_bytes(data)
    print(f"PlantUML: {text_file.resolve()}")
    print(f"Изображение: {image_file.resolve()}")
    if not args.no_open:
        if not webbrowser.open(image_file.resolve().as_uri()):
            print("Откройте изображение по указанному пути вручную.")
    return image_file
