"""Интерфейс командной строки для парсера конфигурационного языка.

Принимает текст из файла или stdin, преобразует в YAML и выводит в stdout.
Ошибки и диагностические сообщения (print()) попадают в stderr.
"""
import argparse
import sys
from pathlib import Path

import yaml
from lark.exceptions import UnexpectedCharacters, UnexpectedToken, VisitError

from src.parser import parse, LangError


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка в YAML"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-f", help="Путь к входному файлу")
    group.add_argument("-t", help="Текст конфигурации (debug)")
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
    except FileNotFoundError:
        print(f"error: file not found: {args.f}", file=sys.stderr)
        sys.exit(1)
    except (UnexpectedCharacters, UnexpectedToken, VisitError, LangError) as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
    yaml.dump(result, sys.stdout, allow_unicode=True, sort_keys=False, default_flow_style=False)


if __name__ == "__main__":
    main()