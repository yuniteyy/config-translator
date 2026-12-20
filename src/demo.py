"""Convenient interactive demonstrations for the project defense."""
from pathlib import Path
from pprint import pprint
import subprocess
import sys

from lark.exceptions import UnexpectedInput
import yaml

from src.compiler import compile_config
from src.main import main as translate_file
from src.parser import parse

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ("network", "game", "weather")
SAMPLE = "10 -> limit\n{ users: |limit|; nested: [1, [2, |limit|]]; }"


def show_parser():
    """Demonstrate the actual Lark parse tree (stage 1)."""
    print("\nЭтап 1. Синтаксический анализ (Lark)")
    print(SAMPLE)
    print("Дерево разбора:")
    print(parse(SAMPLE).pretty(), end="")
    return 0


def show_constants():
    """Demonstrate evaluation into Python values (stage 2)."""
    print("\nЭтап 2. Вычисление констант и вложенных значений")
    print(SAMPLE)
    print("Данные после трансляции (Python):")
    pprint(compile_config(SAMPLE), sort_dicts=False)
    return 0


def show_example(name):
    """Read an actual example and show its YAML translation."""
    path = ROOT / "examples" / f"{name}.cfg"
    print(f"\n--- {path.name}: входной файл ---")
    print(path.read_text(encoding="utf-8-sig").rstrip())
    print("--- YAML ---")
    return translate_file(["-i", str(path)])


def show_examples():
    """Demonstrate CLI translation of three domains (stage 3)."""
    print("\nЭтап 3. Перевод файлов в YAML: три предметные области")
    results = [show_example(name) for name in EXAMPLES]
    return int(any(results))


def run_tests():
    """Actually execute unittest and preserve its exit status (stage 4)."""
    print("\nЭтап 4. Автоматические тесты", flush=True)
    command = [sys.executable, "-m", "unittest", "discover", "-v"]
    return subprocess.run(command, cwd=ROOT, check=False).returncode


def show_docs():
    """Show how to access the documentation (stage 5)."""
    print("\nЭтап 5. Документация проекта — README.md")
    print("В README описаны грамматика, команды и примеры.")
    if sys.platform == "darwin":
        command = "open -a TextEdit README.md"
    elif sys.platform == "win32":
        command = "notepad README.md"
    else:
        command = "cat README.md"
    print(f"Открыть документацию: {command}")
    print("Справка по исходной CLI:")
    try:
        translate_file(["--help"])
    except SystemExit as error:
        return error.code
    return 0


def show_translation(source):
    """Translate user input or report a real syntax/semantic error."""
    try:
        value = compile_config(source)
        print(yaml.safe_dump(value, allow_unicode=True, sort_keys=False),
              end="")
    except (ValueError, UnexpectedInput) as error:
        print(f"Ошибка: {error}")
        return 1
    return 0


def show_errors():
    """Check syntax and undefined-constant handling with invalid inputs."""
    print("\nПроверка ошибок (ошибки ниже ожидаются)")
    sources = ("[1, 2", "{ port: |unknown|; }")
    results = []
    for source in sources:
        print(f"Вход: {source}")
        results.append(show_translation(source))
    return int(not all(results))


def custom_input():
    """Accept a custom configuration, including multiple lines."""
    print("\nПример: 100 -> limit { users: |limit|; }")
    print("Введи конфигурацию. Пустая строка завершает ввод.")
    lines = []
    try:
        while True:
            line = input("cfg> ")
            if not line.strip():
                break
            lines.append(line)
    except EOFError:
        pass
    if not lines:
        return 0
    print("--- YAML ---")
    return show_translation("\n".join(lines))


def show_all():
    """Run all non-interactive demonstrations and tests in sequence."""
    actions = (show_parser, show_constants, show_examples, run_tests,
               show_docs, show_errors)
    results = [action() for action in actions]
    status = int(any(results))
    print("\nИтог: " + ("есть ошибки" if status else "все проверки прошли"))
    return status


ACTIONS = {
    "1": show_parser, "parser": show_parser,
    "2": show_constants, "constants": show_constants,
    "3": show_examples, "examples": show_examples,
    "4": run_tests, "test": run_tests, "tests": run_tests,
    "5": show_docs, "docs": show_docs,
    "6": custom_input, "custom": custom_input,
    "7": show_errors, "errors": show_errors,
    "8": show_all, "all": show_all,
}

MENU = """
=== config-translator | Вариант 14 ===
1. Этап 1 — дерево разбора
2. Этап 2 — константы и вложенность
3. Этап 3 — три примера (вход и YAML)
4. Этап 4 — автоматические тесты
5. Этап 5 — документация и справка
6. Ввести свою конфигурацию
7. Показать обработку ошибок
8. Запустить все этапы и тесты
0. Выход
"""


def menu():
    """Run selected actions until the user exits."""
    while True:
        print(MENU)
        try:
            choice = input("Выбери номер: ").strip()
        except (EOFError, KeyboardInterrupt):
            return 0
        if choice == "0":
            return 0
        action = ACTIONS.get(choice)
        if action is None:
            print("Выбери число от 0 до 8.")
            continue
        status = action()
        if status:
            print(f"Код завершения: {status}")
        try:
            input("\nEnter — вернуться в меню...")
        except (EOFError, KeyboardInterrupt):
            return 0


def main(argv=None):
    """Dispatch shortcuts while keeping the original CLI available."""
    args = sys.argv[1:] if argv is None else argv
    if not args:
        return menu()
    if len(args) == 1:
        name = args[0].lower()
        if name in ACTIONS:
            return ACTIONS[name]()
        if name in EXAMPLES:
            return show_example(name)
        if name == "help":
            print(MENU)
            command = "run" if sys.platform == "win32" else "bash run.sh"
            for name in ("test", "all", "custom", "network"):
                print(f"{command} {name}")
            print(f"{command} -i FILE — обычный перевод файла в YAML")
            return 0
    return translate_file(args)


if __name__ == "__main__":
    sys.exit(main())
