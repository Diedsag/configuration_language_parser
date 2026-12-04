# Configuration Language Parser (Вариант 26)

## 1. Общее описание

Инструмент командной строки для разбора учебного конфигурационного языка
(вариант 26) и преобразования его в YAML. Читает конфигурацию из файла,
вычисляет константные выражения на этапе трансляции и выводит результат
в стандартный поток вывода (stdout).

### Поддерживаемые конструкции языка

| Конструкция | Синтаксис | Пример |
|---|---|---|
| Числа | `\d+` | `42` |
| Строки | `"..."` | `"Hello"` |
| Имена | `[a-zA-Z][a-zA-Z0-9]*` | `maxValue` |
| Словари | `begin ... end` | `begin name := "Alice"; end` |
| Константы | `var имя значение` | `var base 100` |
| Вычисления | `\|...\|` (постфикс) | `\|base offset +\|` |

Имена не содержат подчёркиваний и не начинаются с цифры.
Строки — в двойных кавычках, экранирование не поддерживается.

### Операции для константных вычислений

1. `+` — сложение двух чисел (только числа).
2. `ord()` — код символа (Unicode); принимает строку ровно из одного символа.
3. `print()` — отладочный вывод значения в stderr; значение остаётся на стеке.

## 2. Описание всех функций и настроек

### Интерфейс командной строки

```bash
python -m src.main -f <путь_к_файлу>
python -m src.main -t "<текст конфигурации>"
```

| Флаг | Назначение |
|---|---|
| `-f` | Путь к входному файлу с конфигурацией |
| `-t` | Текст конфигурации напрямую (отладка) |

Требуется ровно один из флагов `-f` или `-t`.

### Потоки вывода и коды возврата

- stdout — только итоговый YAML-документ.
- stderr — вывод `print()` и сообщения об ошибках.
- Код возврата: 0 — успех; 1 — ошибка файла/разбора/вычисления;
  2 — неверные аргументы командной строки.

### Поведение констант

- Константа объявляется через `var имя значение` до её использования.
- Обращение к необъявленной константе — ошибка.
- Повторное объявление перезаписывает значение.
- Объявления `var` не попадают в итоговый YAML.

### Грамматика (EBNF)

```
start   := dict
dict    := assign* "begin" pair* "end"
assign  := "var" name value
pair    := name ":=" value ";"
value   := NUMBER | STRING | dict | "|" expr "|"
expr    := (STRING | OPER | NUMBER | var_ref)+
var_ref := name
name    := /[A-Za-z][A-Za-z0-9]*/
NUMBER  := /\d+/
STRING  := /"[^"]*"/
OPER    := "+" | "ord" | "print"
```

## 3. Команды сборки и запуска тестов

### Установка зависимостей

```bash
pip install lark pyyaml pytest pytest-cov
```

### Запуск

```bash
python -m src.main -f examples/webserver.conf
run.bat
```

### Тесты

```bash
pytest tests/ -v
pytest tests/ --cov=src
```

## 4. Примеры использования

### Пример 1: конфигурация веб-сервера (examples/webserver.conf)

```
var basePort 8000
var offset 80

begin
    server := begin
        host := "localhost";
        port := |basePort offset +|;
        timeout := 30;
    end;
    database := begin
        url := "postgres://localhost:5432/app";
        poolSize := 10;
    end;
end
```

Результат:

```yaml
server:
  host: localhost
  port: 8080
  timeout: 30
database:
  url: postgres://localhost:5432/app
  poolSize: 10
```

### Пример 2: конфигурация персонажа (examples/game_character.conf)

```
var baseHp 100
var bonus 50

begin
    character := begin
        name := "Warrior";
        level := 5;
        hp := |baseHp bonus +|;
        attack := |baseHp 50 +|;
        tag := |"W" ord|;
    end;
    inventory := begin
        weapon := "Sword";
        armor := "Plate";
    end;
end
```

Результат:

```yaml
character:
  name: Warrior
  level: 5
  hp: 150
  attack: 150
  tag: 87
inventory:
  weapon: Sword
  armor: Plate
```