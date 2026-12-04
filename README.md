# Configuration Language Parser (Вариант 26)

## 1. Общее описание

Инструмент командной строки для разбора учебного конфигурационного языка и преобразования его в формат **YAML**. Парсер читает входной файл с конфигурацией, вычисляет константные выражения на этапе трансляции и выводит результат в стандартный поток вывода (stdout).

### Поддерживаемые конструкции языка

| Конструкция | Синтаксис | Пример |
|-------------|-----------|--------|
| Числа | `\d+` | `42` |
| Строки | `"..."` | `"Hello"` |
| Имена | `[a-zA-Z][a-zA-Z0-9]*` | `maxValue` |
| Словари | `begin ... end` | `begin name := "Alice"; end` |
| Константы | `var имя значение` | `var base 100` |
| Вычисления | `\|...\|` (постфикс) | `\|base offset +\|` |

### Операции для константных вычислений

1. **Сложение** (`+`) — арифметическая сумма двух чисел
2. **ord()** — получение ASCII-кода символа (работает со строками длины 1)
3. **print()** — отладочный вывод значения в `stderr` (оставляет значение в стеке)

## 2. Описание всех функций и настроек

### Интерфейс командной строки

```bash
python -m src.main -f <путь_к_файлу>
```

**Параметры:**

| Флаг | Назначение |
|------|-----------|
| `-f, --file` | Путь к входному файлу с конфигурацией (обязательный) |

**Потоки вывода:**

- `stdout` — итоговый YAML-документ (только валидный YAML, без мусора)
- `stderr` — диагностические сообщения, ошибки разбора и вывод функции `print()`

> **Важно:** функция `print()` направляет свой вывод в `stderr`, чтобы не нарушать целостность выходного YAML в `stdout`. Значение при этом остаётся на стеке, поэтому `|10 print 5 +|` выведет `10` в stderr и вернёт `15` как результат выражения.

### Грамматика (EBNF)

```
start     := dict
value     := NUMBER | STRING | dict | "|" expr "|"
NUMBER    := /\d+/
STRING    := /"[^"]*"/
dict      := assign* "begin" pair* "end"
pair      := name ":=" value ";"
name      := /[A-Za-z][A-Za-z0-9]*/
assign    := "var" name value
expr      := (STRING | OPER | NUMBER | var_ref)+
var_ref   := name
OPER      := "+" | "ord" | "print"
```

## 3. Команды сборки и запуска тестов

### Установка зависимостей

```bash
pip install lark pyyaml pytest
```

### Запуск парсера

```bash
# Из файла конфигурации
python -m src.main -f examples/webserver.conf

# Через скрипт-обёртку (Windows)
run.bat examples/webserver.conf
```

### Запуск тестов

```bash
# Обычный запуск
pytest tests/ -v

# С измерением покрытия
pytest tests/ --cov=src
```

## 4. Примеры использования

### Пример 1: Конфигурация веб-сервера

**Входной файл** `examples/webserver.conf`:

```
var default_port 8080
var max_connections 1000

begin
    server := begin
        host := "localhost";
        port := default_port;
        max_conn := max_connections;
        timeout := 30;
    end;
    
    database := begin
        url := "postgres://localhost:5432/app";
        pool_size := 10;
    end;
    
    debug := true;
end
```

**Запуск:**

```bash
python -m src.main -f examples/webserver.conf
```

**Результат (YAML):**

```yaml
server:
  host: localhost
  port: 8080
  max_conn: 1000
  timeout: 30
database:
  url: postgres://localhost:5432/app
  pool_size: 10
debug: true
```

### Пример 2: Конфигурация персонажа в игре

**Входной файл** `examples/game_character.conf`:

```
var base_hp 100
var base_attack 50
var level_bonus 10

begin
    character := begin
        name := "Warrior";
        level := 5;
        hp := |base_hp level level_bonus * +|;
        attack := |base_attack level level_bonus * +|;
        defense := 25;
        skills := begin
            skill1 := "Slash";
            skill2 := "Shield";
        end;
    end;
    
    start_char := |"W" ord|;
end
```

**Запуск:**

```bash
python -m src.main -f examples/game_character.conf
```

**Результат (YAML):**

```yaml
character:
  name: Warrior
  level: 5
  hp: 150
  attack: 100
  defense: 25
  skills:
    skill1: Slash
    skill2: Shield
start_char: 87
```