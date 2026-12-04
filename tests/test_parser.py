"""Тесты модуля разбора конфигурационного языка (вариант 26)."""

import pytest
from lark.exceptions import UnexpectedToken, UnexpectedCharacters

from src.parser import parse, LangError

NUM_SIMPLE = 1
NUM_MULTI = 13
NUM_LARGE = 1356447787
STR_HELLO = "Hello world!"
VAR_A = 42
VAR_B = 6
CHAR_H = "H"
CHAR_K = "K"
ORD_H = 72
ORD_K = 75
SUM_1_3 = 4
SUM_ORD = 76
SUM_COMBINED = 147
NESTED_X1 = 1
NESTED_X2 = 3
NESTED_X3 = 5
DEEP_Y1 = 3
DEEP_Y2 = 7
ERR_VAR_NOT_FOUND = "Variable not found: "
ERR_ORD_LEN = "Ord is used only for single-character strings"
ERR_ADD_TYPES = "Addition is allowed only between numbers"
ERR_STACK_EXTRA = "Expression is incorrect"
ERR_PRINT_EMPTY = "Not enough operands for print"
NUM_Y = 79
SUM_WITH_VAR = 46
SUM_CHAIN = 10
DEEP_C = 99
NUM_X3 = 551
VAR_REDECLARED = 2
VAR_NESTED = 2
ORD_A = 65
ORD_A_PLUS_ONE = 66
ERR_ADD_EMPTY = "Not enough operands for addition"
ERR_ORD_EMPTY = "Not enough operands for ord"



def test_num_single() -> None:
    """Одно число в словаре."""
    assert parse("begin x := 1; end") == {"x": NUM_SIMPLE}


def test_num_multiple() -> None:
    """Несколько чисел в одном словаре."""
    assert parse(
        "begin x := 13; y := 79; end"
    ) == {"x": NUM_MULTI, "y": NUM_Y}


def test_num_large() -> None:
    """Большое число без переполнения."""
    assert parse(
        "begin x := 1356447787; end"
    ) == {"x": NUM_LARGE}



def test_string_basic() -> None:
    """Строка с пробелами и знаками препинания."""
    assert parse(
        'begin x := "Hello world!"; end'
    ) == {"x": STR_HELLO}


def test_string_in_dict() -> None:
    """Строка как значение во вложенном словаре."""
    assert parse(
        'begin outer := begin inner := "val"; end; end'
    ) == {"outer": {"inner": "val"}}



def test_dict_flat() -> None:
    """Плоский словарь с тремя парами."""
    assert parse(
        "begin x := 1; y := 3; z := 5; end"
    ) == {"x": NESTED_X1, "y": NESTED_X2, "z": NESTED_X3}


def test_dict_nested() -> None:
    """Словарь внутри словаря (2 уровня)."""
    assert parse(
        "begin x := begin x1 := 1; x2 := 3; x3 := 5; end; end"
    ) == {
        "x": {
            "x1": NESTED_X1,
            "x2": NESTED_X2,
            "x3": NESTED_X3,
        }
    }


def test_dict_deep_three_levels() -> None:
    """Словарь в словаре в словаре (3 уровня вложенности)."""
    assert parse(
        "begin a := begin b := begin c := 99; end; end; end"
    ) == {"a": {"b": {"c": DEEP_C}}}


def test_dict_mixed_values() -> None:
    """Словарь с числами, строками и вложенным словарём."""
    assert parse(
        'begin num := 42; text := "hi"; sub := begin k := 1; end; end'
    ) == {
        "num": VAR_A,
        "text": "hi",
        "sub": {"k": NESTED_X1},
    }


def test_dict_whitespace_tolerance() -> None:
    """Парсинг игнорирует произвольные пробелы и переводы строк."""
    assert parse(
        "begin        x := \n\n begin x1 := \n\n\n 1;"
        " x2 :=            3; x3:=5;end;end"
    ) == {
        "x": {
            "x1": NESTED_X1,
            "x2": NESTED_X2,
            "x3": NESTED_X3,
        }
    }



def test_var_numbers() -> None:
    """Две числовые константы, использованные в выражениях."""
    assert parse(
        "var a 13\nvar b 6\nbegin x := |a|; y := |b|; end"
    ) == {"x": NUM_MULTI, "y": VAR_B}


def test_var_string() -> None:
    """Строковая константа."""
    assert parse(
        'var name "Alice"\nbegin x := |name|; end'
    ) == {"x": "Alice"}


def test_var_dict() -> None:
    """Словарь как константа."""
    assert parse(
        "var cfg begin k := 10; end\nbegin x := |cfg|; end"
    ) == {"x": {"k": SUM_CHAIN}}


def test_var_scope_isolation() -> None:
    """Константы не видны между повторными вызовами parse()."""
    parse("var secret 999\nbegin x := |secret|; end")
    with pytest.raises(LangError) as exc_info:
        parse("begin x := |secret|; end")
    assert ERR_VAR_NOT_FOUND + "secret" == str(exc_info.value)



def test_plus_two_numbers() -> None:
    """Сложение двух литералов."""
    assert parse(
        "begin x := |1 3 +|; end"
    ) == {"x": SUM_1_3}


def test_plus_with_var() -> None:
    """Сложение литерала и константы."""
    assert parse(
        "var a 42\nbegin x := |1 3 + a +|; end"
    ) == {"x": SUM_WITH_VAR}


def test_plus_chain() -> None:
    """Цепочка из трёх сложений."""
    assert parse(
        "begin x := |1 2 + 3 + 4 +|; end"
    ) == {"x": SUM_CHAIN}



def test_ord_single_char() -> None:
    """ord() от строки из одного символа."""
    assert parse(
        'var a "H"\nbegin x := |1 3 + a ord +|; end'
    ) == {"x": SUM_ORD}


def test_ord_two_chars_summed() -> None:
    """Два ord() просуммированы."""
    assert parse(
        'begin x := |"H" ord "K" ord +|; end'
    ) == {"x": SUM_COMBINED}



def test_print_keeps_value() -> None:
    """print() выводит в stderr и оставляет значение в стеке."""
    result = parse(
        "var a 42\nbegin x := |1 3 + print a +|; end"
    )
    assert result == {"x": SUM_WITH_VAR}


def test_print_stderr_content(capsys) -> None:
    """print() пишет результат в stderr, а не в stdout."""
    parse(
        "begin x := |1 3 + print|; end"
    )
    captured = capsys.readouterr()
    assert captured.err.strip() == str(SUM_1_3)
    assert captured.out == ""


def test_print_multiple(capsys) -> None:
    """Несколько print() в одном выражении."""
    parse(
        "begin x := |1 print 2 print +|; end"
    )
    captured = capsys.readouterr()
    lines = captured.err.strip().splitlines()
    assert lines[0] == "1"
    assert lines[1] == "2"



def test_comb_nested_dict_calc() -> None:
    """Вложенный словарь + вычисление + print + ord."""
    assert parse(
        'begin x := \n'
        '    begin x1 := begin y1 := 3;'
        ' y2 := |4 3 print +|; end;'
        ' x2 := |"H" ord "K" ord +|;'
        ' x3 := 551; end; end'
    ) == {
        "x": {
            "x1": {"y1": DEEP_Y1, "y2": DEEP_Y2},
            "x2": SUM_COMBINED,
            "x3": NUM_X3,
        }
    }


def test_comb_var_ord_print(capsys) -> None:
    """Константа + ord + print в цепочке."""
    result = parse(
        'var ch "A"\nbegin x := |ch ord print 1 +|; end'
    )
    assert result == {"x": ORD_A_PLUS_ONE}
    captured = capsys.readouterr()
    assert captured.err.strip() == str(ORD_A)
    assert captured.out == ""



def test_err_undeclared_var() -> None:
    """Использование необъявленной константы."""
    with pytest.raises(LangError) as exc_info:
        parse(
            "var a 13\nbegin x := |a|; y := |b|; end"
        )
    assert ERR_VAR_NOT_FOUND + "b" == str(exc_info.value)


def test_err_ord_multi_char() -> None:
    """ord() от строки длиной > 1."""
    with pytest.raises(LangError) as exc_info:
        parse(
            'var a "Hello"\nbegin x := |1 3 + a ord +|; end'
        )
    assert ERR_ORD_LEN in str(exc_info.value)


def test_err_ord_number() -> None:
    """ord() от числа."""
    with pytest.raises(LangError) as exc_info:
        parse(
            "var a 13\nbegin x := |1 3 + a ord +|; end"
        )
    assert ERR_ORD_LEN in str(exc_info.value)


def test_err_ord_empty_string() -> None:
    """ord() от пустой строки."""
    with pytest.raises(LangError) as exc_info:
        parse(
            'var a ""\nbegin x := |1 3 + a ord +|; end'
        )
    assert ERR_ORD_LEN in str(exc_info.value)


def test_err_add_non_numbers() -> None:
    """Сложение строки и числа."""
    with pytest.raises(LangError) as exc_info:
        parse(
            'var a ""\nbegin x := |1 3 + a +|; end'
        )
    assert ERR_ADD_TYPES in str(exc_info.value)


def test_err_extra_stack_items() -> None:
    """Лишние элементы в стеке после вычисления."""
    with pytest.raises(LangError) as exc_info:
        parse(
            "begin x := |1 2 3 +|; end"
        )
    assert ERR_STACK_EXTRA in str(exc_info.value)


def test_err_print_empty_stack() -> None:
    """print() при пустом стеке."""
    with pytest.raises(LangError) as exc_info:
        parse(
            "begin x := |print|; end"
        )
    assert ERR_PRINT_EMPTY in str(exc_info.value)


def test_err_empty_expr_syntax() -> None:
    """Пустое выражение || — синтаксическая ошибка парсера."""
    with pytest.raises(UnexpectedToken):
        parse(
            "begin x := ||; end"
        )


def test_err_missing_begin() -> None:
    """Отсутствует ключевое слово begin."""
    with pytest.raises((UnexpectedToken, UnexpectedCharacters)):
        parse(
            "x := 1; end"
        )

def test_dict_empty() -> None:
    """Пустой словарь допустим."""
    assert parse("begin end") == {}


def test_var_redeclaration() -> None:
    """Повторное объявление перезаписывает значение."""
    assert parse(
        "var a 1\nvar a 2\nbegin x := |a|; end"
    ) == {"x": VAR_REDECLARED}


def test_var_before_nested_dict() -> None:
    """var перед вложенным словарём (assign* внутри dict)."""
    assert parse(
        "begin x := var y 2 begin k := |y|; end; end"
    ) == {"x": {"k": VAR_NESTED}}


def test_err_ord_dict() -> None:
    """ord() от словаря — ошибка языка, а не TypeError."""
    with pytest.raises(LangError) as exc_info:
        parse(
            "var d begin k := 1; end\nbegin x := |d ord|; end"
        )
    assert ERR_ORD_LEN in str(exc_info.value)


def test_err_add_empty_stack() -> None:
    """+ при пустом стеке."""
    with pytest.raises(LangError) as exc_info:
        parse("begin x := |+|; end")
    assert ERR_ADD_EMPTY in str(exc_info.value)


def test_err_ord_empty_stack() -> None:
    """ord при пустом стеке."""
    with pytest.raises(LangError) as exc_info:
        parse("begin x := |ord|; end")
    assert ERR_ORD_EMPTY in str(exc_info.value)