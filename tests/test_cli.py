"""CLI-тесты: файловый ввод, YAML в stdout, ошибки и коды возврата."""
import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RC_OK = 0
RC_ERROR = 1
RC_USAGE = 2
CLI_CONF = "begin x := |1 3 + print|; end"
CLI_EXPECTED = {"x": 4}
PRINTED = "4"


def run_cli(*args: str) -> subprocess.CompletedProcess:
    """Запускает CLI отдельным процессом из корня репозитория."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, "-m", "src.main", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
    )


def test_cli_file_yaml_and_print(tmp_path) -> None:
    """Файл -> чистый YAML в stdout, print() в stderr, код 0."""
    conf = tmp_path / "c.conf"
    conf.write_text(CLI_CONF, encoding="utf-8")
    r = run_cli("-f", str(conf))
    assert r.returncode == RC_OK
    assert yaml.safe_load(r.stdout) == CLI_EXPECTED
    assert r.stderr.strip() == PRINTED


def test_cli_text_flag() -> None:
    """Флаг -t принимает текст конфигурации."""
    r = run_cli("-t", "begin x := 1; end")
    assert r.returncode == RC_OK
    assert yaml.safe_load(r.stdout) == {"x": 1}


def test_cli_missing_file(tmp_path) -> None:
    """Несуществующий файл: код 1, сообщение в stderr, stdout пуст."""
    r = run_cli("-f", str(tmp_path / "nope.conf"))
    assert r.returncode == RC_ERROR
    assert "error" in r.stderr
    assert r.stdout == ""


def test_cli_directory_as_file(tmp_path) -> None:
    """Папка вместо файла: код 1 без трейсбека."""
    r = run_cli("-f", str(tmp_path))
    assert r.returncode == RC_ERROR
    assert "error" in r.stderr
    assert "Traceback" not in r.stderr
    assert r.stdout == ""


def test_cli_bad_encoding(tmp_path) -> None:
    """Файл не в UTF-8: код 1 без трейсбека."""
    bad = tmp_path / "bad.conf"
    bad.write_bytes(b"\xff\xfe\x00")
    r = run_cli("-f", str(bad))
    assert r.returncode == RC_ERROR
    assert "error" in r.stderr
    assert "Traceback" not in r.stderr
    assert r.stdout == ""


def test_cli_syntax_error(tmp_path) -> None:
    """Синтаксическая ошибка: код 1, сообщение, stdout пуст."""
    conf = tmp_path / "bad.conf"
    conf.write_text("begin x := ; end", encoding="utf-8")
    r = run_cli("-f", str(conf))
    assert r.returncode == RC_ERROR
    assert "error" in r.stderr
    assert r.stdout == ""


def test_cli_undeclared_var(tmp_path) -> None:
    """Необъявленная константа: код 1 и понятное сообщение."""
    conf = tmp_path / "u.conf"
    conf.write_text("begin x := |ghost|; end", encoding="utf-8")
    r = run_cli("-f", str(conf))
    assert r.returncode == RC_ERROR
    assert "Variable not found: ghost" in r.stderr
    assert r.stdout == ""


def test_cli_no_args() -> None:
    """Без аргументов: код 2 (ошибка использования)."""
    r = run_cli()
    assert r.returncode == RC_USAGE
    assert r.stdout == ""