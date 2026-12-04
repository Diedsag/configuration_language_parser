"""Интерфейс командной строки парсера конфигурационного языка.

Принимает конфигурацию из файла (-f) или строки (-t), преобразует
в YAML и выводит в stdout. Ошибки и вывод print() идут в stderr.
"""
import argparse
import sys
from pathlib import Path

import yaml
from lark.exceptions import UnexpectedCharacters, UnexpectedToken

from src.parser import parse, LangError


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка в YAML"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-f", help="Путь к входному файлу")
    group.add_argument("-t", help="Текст конфигурации (отладка)")
    return parser.parse_args()


def main() -> None:
    """Главная функция CLI."""
    args = parse_args()
    try:
        if args.f:
            text = Path(args.f).read_text(encoding="utf-8")
        else:
            text = args.t
        result = parse(text)
    except OSError as e:
        print(f"error: cannot read file: {e}", file=sys.stderr)
        sys.exit(1)
    except UnicodeDecodeError:
        print(
            f"error: file is not valid UTF-8: {args.f}",
            file=sys.stderr,
        )
        sys.exit(1)
    except (UnexpectedCharacters, UnexpectedToken, LangError) as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
    yaml.dump(
        result,
        sys.stdout,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    )


if __name__ == "__main__":
    main()